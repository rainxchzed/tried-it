---
verdict: "No"
subject: ml
topic: architecture
also_searched_as:
  - more attention layers fewer mlp layers same parameter count
  - replace feed-forward blocks with attention only blocks
  - attention only layers in a small transformer
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: attention-vs-feed-forward-split
---

# At the same size, does trading feed-forward layers for attention layers help?

## Setup
Small GPTs on TinyStories, 500-token BPE, context 128, AdamW, learning rate 3e-3, batch 32, 5,000 steps. Widths 64 (about 0.32M to 0.37M parameters) and 128 (about 1.13M). Blocks: A = attention plus feed-forward, S = attention only, sizes matched. Control: the plain all-A model of the same size (AAAAA for the 0.32M and 1.13M patterns, AAAAAA for the 0.37M one). 10 seeds per pattern. Gap = final validation loss minus the plain model's (positive is worse), ± 2 standard errors.

## Result
| Pattern | Width | Control | Gap | Better in |
| --- | --- | --- | --- | --- |
| ASASASA | 64 | AAAAA | -0.006 ± 0.016 | 8 of 10 seeds |
| ASSASSASSA | 64 | AAAAAA | -0.008 ± 0.014 | 6 of 10 |
| ASASASA | 128 | AAAAA | +0.0003 ± 0.0057 | 5 of 10 |

No measurable gain: every gap is inside its ± 2 SE band. Every attention-heavy pattern was slower per step than its control.

## Scope
Tiny models (0.32M to 1.13M parameters), TinyStories, 128-token context, 5,000 steps, one learning rate for every pattern; bigger models not tested. Speed: only the ranking holds, because some runs shared the machine with other work. At real scale, extra attention layers also mean a bigger KV cache.

## What would change this
A clear gain from extra attention at larger size, longer context (where attention may matter more), or a learning rate tuned per pattern.

## Links
- Code: [`train_gpt.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/train_gpt.py)
- Data: final losses of every run, both widths, in [`exp/summary_arch.csv`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/exp/summary_arch.csv); width-128 training logs in [`exp/d128_*`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp).
