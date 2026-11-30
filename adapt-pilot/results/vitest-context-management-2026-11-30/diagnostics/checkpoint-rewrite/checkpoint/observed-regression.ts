import type { Vitest } from '../core'
import type { TestSpecification } from '../test-specification'
import type { TestSequencer } from './types'
import { slash } from '@vitest/utils/helpers'
import { relative, resolve } from 'pathe'
import { hash } from '../hash'
import { readDurationHistory, getDuration, hasDuration } from '../duration-history'
import { matchShard } from '../shard-affinity'
import { imbalanceRatio, shardLoads } from '../shard-analytics'

export class BaseSequencer implements TestSequencer {
  protected ctx: Vitest
  private durationSortHistory: Awaited<ReturnType<typeof readDurationHistory>> = null

  constructor(ctx: Vitest) {
    this.ctx = ctx
  }

  // async so it can be extended by other sequelizers
  public async shard(files: TestSpecification[]): Promise<TestSpecification[]> {
    const { config } = this.ctx
    const { index, count } = config.shard!
    const seq = config.sequence
    const history = await readDurationHistory(config.root, seq.durationHistoryPath!, seq.durationHistoryTTL!)
    const paths = files.map(f => slash(relative(config.root, f.moduleId)))
    const durations = files.map(f => getDuration(history, config.root, f.moduleId, seq.durationHistoryTTL!, seq.durationSmoothing!))
    const assignments = Array.from({ length: count }, () => [] as number[])
    const loads = Array(count).fill(0)
    const add = (file: number, shard: number) => { assignments[shard].push(file); loads[shard] += durations[file] }
    const strategy = seq.shardStrategy!
    if (!history) {
      if (seq.durationFallbackStrategy === 'equal-split') {
        files.map((_, i) => i).sort((a, b) => paths[a].localeCompare(paths[b])).forEach((f, i) => add(f, i % count))
      }
      else {
        const sorted = files.map((spec, i) => ({ i, hash: hash('sha1', resolve(slash(config.root), slash(spec.moduleId)).slice(config.root.length), 'hex') })).sort((a, b) => a.hash.localeCompare(b.hash))
        for (let shard = 1; shard <= count; shard++) {
          const [start, end] = this.calculateShardRange(files.length, shard, count)
          sorted.slice(start, end).forEach(x => add(x.i, shard - 1))
        }
      }
    }
    else if (strategy === 'hash') {
      const slow = files.map((_, i) => i).filter(i => durations[i] > seq.isolateSlowThreshold!)
      const remaining = files.map((_, i) => i).filter(i => !slow.includes(i))
      if (slow.length >= count) {
        slow.forEach((f, i) => add(f, Math.min(i, count - 1)))
        remaining.forEach(f => add(f, count - 1))
      }
      else {
        slow.forEach((f, i) => add(f, i))
        const sorted = remaining.map(i => ({ i, hash: hash('sha1', resolve(slash(config.root), slash(files[i].moduleId)).slice(config.root.length), 'hex') })).sort((a, b) => a.hash.localeCompare(b.hash))
        for (let shard = 1; shard <= count; shard++) {
          const [start, end] = this.calculateShardRange(remaining.length, shard, count)
          sorted.slice(start, end).forEach(x => add(x.i, shard - 1))
        }
      }
    }
    else {
      const all = files.map((_, i) => i)
      const allocateLpt = (todo: number[]) => {
        todo.sort((a, b) => durations[b] - durations[a] || paths[a].localeCompare(paths[b]))
        for (const f of todo) {
          let target = 0
          for (let j = 1; j < count; j++) if (loads[j] < loads[target]) target = j
          add(f, target)
        }
      }
      const strategyForRest = strategy === 'affinity' ? 'time' : strategy
      const slow = all.filter(i => durations[i] > seq.isolateSlowThreshold!)
      const remaining = all.filter(i => !slow.includes(i))
      if (slow.length >= count) {
        slow.forEach((f, i) => add(f, Math.min(i, count - 1)))
        remaining.forEach(f => add(f, count - 1))
      }
      else {
        slow.forEach((f, i) => add(f, i))
        if (strategy === 'affinity') {
          let matched = 0
          const unmatched: number[] = []
          for (const f of remaining) {
            const target = matchShard(paths[f], seq.shardAffinityRules!)
            if (target === undefined) unmatched.push(f)
            else { add(f, Math.min(target, count - 1)); matched++ }
          }
          if (!matched) allocateLpt(remaining)
          else allocateLpt(unmatched)
        }
        else if (strategyForRest === 'round-robin') {
          remaining.sort((a, b) => durations[b] - durations[a] || paths[a].localeCompare(paths[b]))
          let pointer = 0, direction = 1
          for (const f of remaining) {
            add(f, pointer)
            const next = pointer + direction
            if (next < 0 || next >= count) { direction *= -1; pointer = Math.max(0, Math.min(count - 1, next)) }
            else pointer = next
          }
        }
        else allocateLpt(remaining)
      }
    }
    const ratio = imbalanceRatio(shardLoads(assignments, durations))
    if (seq.rebalanceThreshold! > 0 && ratio < seq.rebalanceThreshold!) this.ctx.logger.warn(`Shard duration imbalance: ratio=${ratio.toFixed(2)} threshold=${seq.rebalanceThreshold!.toFixed(2)}`)
    return assignments[index - 1].map(i => files[i])
  }

  // async so it can be extended by other sequelizers
  public async sort(files: TestSpecification[]): Promise<TestSpecification[]> {
    const cache = this.ctx.cache
    if (this.ctx.config.sequence.durationBasedSorting) this.durationSortHistory = await readDurationHistory(this.ctx.config.root, this.ctx.config.sequence.durationHistoryPath!, this.ctx.config.sequence.durationHistoryTTL!)
    return [...files].sort((a, b) => {
      // "sequence.groupOrder" is higher priority
      const groupOrderDiff = a.project.config.sequence.groupOrder - b.project.config.sequence.groupOrder
      if (groupOrderDiff !== 0) {
        return groupOrderDiff
      }

      // Projects run sequential
      if (a.project.name !== b.project.name) {
        return a.project.name < b.project.name ? -1 : 1
      }

      // Isolated run first
      if (a.project.config.isolate && !b.project.config.isolate) {
        return -1
      }
      if (!a.project.config.isolate && b.project.config.isolate) {
        return 1
      }

      if (a.project.config.sequence.durationBasedSorting) {
        const history = this.durationSortHistory
        const da = getDuration(history, this.ctx.config.root, a.moduleId, a.project.config.sequence.durationHistoryTTL!, a.project.config.sequence.durationSmoothing!)
        const db = getDuration(history, this.ctx.config.root, b.moduleId, b.project.config.sequence.durationHistoryTTL!, b.project.config.sequence.durationSmoothing!)
        const knownA = hasDuration(history, this.ctx.config.root, a.moduleId, a.project.config.sequence.durationHistoryTTL!)
        const knownB = hasDuration(history, this.ctx.config.root, b.moduleId, b.project.config.sequence.durationHistoryTTL!)
        if (knownA !== knownB) return knownA ? -1 : 1
        if (da !== db) return db - da
        return knownA ? a.moduleId.localeCompare(b.moduleId) : 0
      }

      const keyA = `${a.project.name}:${relative(this.ctx.config.root, a.moduleId)}`
      const keyB = `${b.project.name}:${relative(this.ctx.config.root, b.moduleId)}`

      const aState = cache.getFileTestResults(keyA)
      const bState = cache.getFileTestResults(keyB)

      if (!aState || !bState) {
        const statsA = cache.getFileStats(keyA)
        const statsB = cache.getFileStats(keyB)

        // run unknown first
        if (!statsA || !statsB) {
          return !statsA && statsB ? -1 : !statsB && statsA ? 1 : 0
        }

        // run larger files first
        return statsB.size - statsA.size
      }

      // run failed first
      if (aState.failed && !bState.failed) {
        return -1
      }
      if (!aState.failed && bState.failed) {
        return 1
      }

      // run longer first
      return bState.duration - aState.duration
    })
  }

  // Calculate distributed shard range [start, end] distributed equally
  private calculateShardRange(filesCount: number, index: number, count: number): [number, number] {
    const baseShardSize = Math.floor(filesCount / count)
    const remainderTestFilesCount = filesCount % count
    if (remainderTestFilesCount >= index) {
      const shardSize = baseShardSize + 1
      const shardStart = shardSize * (index - 1)
      const shardEnd = shardSize * index
      return [shardStart, shardEnd]
    }

    const shardStart = remainderTestFilesCount * (baseShardSize + 1) + (index - remainderTestFilesCount - 1) * baseShardSize
    const shardEnd = shardStart + baseShardSize
    return [shardStart, shardEnd]
  }
}
