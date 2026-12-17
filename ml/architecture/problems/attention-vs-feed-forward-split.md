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

| Width | Tried | Pattern | Gap | Verdict |
| --- | --- | --- | --- | --- |
| 64 | [Less attention, more feed-forward](../trade-attention-for-feed-forward.md) | AMAMAM | +0.034 ± 0.013 | No |
| 64 | [Less attention, more feed-forward](../trade-attention-for-feed-forward.md) | AMAMAMA | +0.012 ± 0.010 | No |
| 64 | [Less attention, more feed-forward](../trade-attention-for-feed-forward.md) | AAAAMMM | +0.029 ± 0.008 | No |
| 64 | [Less feed-forward, more attention](../trade-feed-forward-for-attention.md) | ASASASA | -0.006 ± 0.016 | No |
| 64 | [Less feed-forward, more attention](../trade-feed-forward-for-attention.md) | ASSASSASSA | -0.008 ± 0.014 | No |
| 64 | [Feed-forward stacked at the top](../stack-feed-forward-at-top.md) | AAAAMMM against AMAMAMA | +0.017 ± 0.010 | No |
| 128 | [Less attention, more feed-forward](../trade-attention-for-feed-forward.md) | AMAMAM | +0.012 ± 0.006 | No |
| 128 | [Less feed-forward, more attention](../trade-feed-forward-for-attention.md) | ASASASA | +0.0003 ± 0.0057 | No |

Gap: final validation loss minus the plain all-A model of the same size (positive is worse), ± 2 standard errors. The stacking row compares two orderings of the same blocks instead.

## Comparable?

Within one width, yes: same data (TinyStories), 128-token context, 5,000 steps, one learning rate, same gap measure. Across widths, no: widths 64 and 128 are different model sizes (about 0.32M to 0.37M parameters against 1.13M).
