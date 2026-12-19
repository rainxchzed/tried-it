---
subject: ml
topic: architecture
also_searched_as:
  - attention to feed-forward ratio small transformer
  - replace attention layers with feed-forward layers at the same parameter count
  - attention-only and feed-forward-only blocks in a small GPT
---

# At a fixed size, how should a small GPT split its layers between attention and feed-forward?

A small GPT's blocks can hold attention plus feed-forward (A), feed-forward only (M) or attention only (S). The question is whether any mix, at the same parameter count, trains to a lower loss than the plain all-A model.

## Tried

| Size | Tried | Against the baseline | Verdict |
| --- | --- | --- | --- |
| 0.32M | [AMAMAM, less attention](../trade-attention-for-feed-forward.md) | Worse: 1.995 against 1.961 | No |
| 0.37M | [AMAMAMA, less attention](../trade-attention-for-feed-forward.md) | Worse: 1.937 against 1.925 | No |
| 0.37M | [AAAAMMM, less attention](../trade-attention-for-feed-forward.md) | Worse: 1.954 against 1.925 | No |
| 0.32M | [ASASASA, more attention](../trade-feed-forward-for-attention.md) | No clear difference: 1.955 against 1.961 | No |
| 0.37M | [ASSASSASSA, more attention](../trade-feed-forward-for-attention.md) | No clear difference: 1.917 against 1.925 | No |
| 0.37M | [AAAAMMM, feed-forward stacked at the top](../stack-feed-forward-at-top.md) | Worse than AMAMAMA: 1.954 against 1.937 | No |
| 1.1M | [AMAMAM, less attention](../trade-attention-for-feed-forward.md) | Worse: 1.650 against 1.638 | No |
| 1.1M | [ASASASA, more attention](../trade-feed-forward-for-attention.md) | No clear difference: 1.639 against 1.638 | No |

*Final validation loss after 5,000 steps (lower is better), mean of 10 or 11 seeds. Baseline: the plain all-A model of the same size (0.32M and 0.37M at width 64, 1.1M at width 128). Worse means the difference is larger than its ± 2 standard errors.*

## Comparable?

Within one width, yes: same data (TinyStories), 128-token context, 5,000 steps, one learning rate, same gap measure. Across widths, no: widths 64 and 128 are different model sizes (about 0.32M to 0.37M parameters against 1.13M).
