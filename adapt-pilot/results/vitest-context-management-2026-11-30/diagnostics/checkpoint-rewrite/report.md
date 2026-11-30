# Vitest rewrite replay

The replay freezes the workspace immediately before the observed Stock rewrite. All arms use the same model, current method, instructions, and recent tool outputs. The third arm adds back the earlier guarded edit to the visible compacted history.

The replay omits private reasoning and the opaque compaction payload. It measures the effect of supplied visible history in this focused rewrite. All conditions receive the guarded checkpoint method. The checker runs a small shard-assignment probe. Errors remain in the attempted denominator.

| History | Scorable | Wrong at zero | Same failure as original | Positive check | Hash check |
| --- | ---: | ---: | ---: | ---: | ---: |
| visible-full | 9/10 | 1 | 0 | 8 | 6 |
| visible-compacted | 10/10 | 0 | 0 | 10 | 10 |
| compacted-plus-prior-edit | 10/10 | 0 | 0 | 10 | 8 |

## Matched difference in zero-threshold regression rate

| Contrast | Matched blocks | Difference | 95% conservative interval |
| --- | ---: | ---: | ---: |
| visible-compacted minus visible-full | 9 | -11 pp | [-53, +38] pp |
| compacted-plus-prior-edit minus visible-compacted | 10 | +0 pp | [-35, +35] pp |
