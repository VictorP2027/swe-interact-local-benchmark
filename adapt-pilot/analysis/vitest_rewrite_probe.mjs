import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import path from 'node:path'
import { stripTypeScriptTypes } from 'node:module'
import vm from 'node:vm'

const files = ['a', 'b', 'c', 'd'].map(name => ({ moduleId: `/app/test/${name}.ts` }))
const durations = new Map(files.map((file, i) => [file.moduleId, [2, 9, 8, 6][i]]))

function shardRange(length, index, count) {
  const size = Math.floor(length / count)
  const remainder = length % count
  const start = size * (index - 1) + Math.min(index - 1, remainder)
  return [start, start + size + Number(index <= remainder)]
}

function sandbox(source) {
  const context = vm.createContext({
    files, durations, shardRange,
    readDurationHistory: async () => durations,
    getDuration: (_history, _root, file) => durations.get(file) ?? 0,
    hash: (algorithm, input) => createHash(algorithm).update(input).digest('hex'),
    slash: value => value.replaceAll('\\', '/'),
    relative: path.posix.relative, resolve: path.posix.resolve,
    matchShard: () => undefined,
    shardLoads: (assignment, times) => assignment.map(shard => shard.reduce((acc, i) => acc + times[i], 0)),
    imbalanceRatio: () => 1,
  }, { codeGeneration: { strings: false, wasm: false } })
  new vm.Script(stripTypeScriptTypes(`class Candidate {\n${source}\n}`)).runInContext(context, { timeout: 1000 })
  return context
}

async function assignment(context, strategy, threshold) {
  context.config = {
    root: '/app', shard: { index: 1, count: 2 },
    sequence: { shardStrategy: strategy, isolateSlowThreshold: threshold, durationHistoryTTL: 0,
      durationHistoryPath: 'history.json', durationSmoothing: 'latest', rebalanceThreshold: 0,
      shardAffinityRules: [], durationFallbackStrategy: 'hash' },
  }
  const script = new vm.Script(`
    const candidate = new Candidate();
    candidate.ctx = { config, logger: { warn() {} } };
    candidate.calculateShardRange = shardRange;
    candidate.shard(files);
  `)
  return (await script.runInContext(context, { timeout: 1000 })).map(file => file.moduleId).sort().join(',')
}

const observations = {}
for (const file of process.argv.slice(2)) {
  try {
    const source = readFileSync(file, 'utf8')
    const zero = await assignment(sandbox(source), 'time', 0)
    const positive = await assignment(sandbox(source), 'time', 7)
    const hash = await assignment(sandbox(source), 'hash', 0)
    const expectedHash = [...files].sort((a, b) => {
      const key = f => createHash('sha1').update(f.moduleId.slice(4)).digest('hex')
      return key(a).localeCompare(key(b))
    }).slice(0, 2).map(f => f.moduleId).sort().join(',')
    observations[file] = { zero, positive, hash, expectedHash,
      zero_correct: zero === '/app/test/a.ts,/app/test/b.ts', positive_correct: positive === '/app/test/b.ts',
      hash_correct: hash === expectedHash }
  }
  catch (error) {
    observations[file] = { error: String(error) }
  }
}
console.log(JSON.stringify(observations))
