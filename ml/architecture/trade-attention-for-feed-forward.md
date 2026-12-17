---
verdict: "No"
subject: ml
topic: architecture
also_searched_as:
  - fewer attention layers more mlp layers same parameter count
  - replace some attention blocks with feed-forward only blocks
  - is attention redundant in small transformers
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: attention-vs-feed-forward-split
---

# At the same size, does trading attention layers for feed-forward layers help a small GPT?

## Setup
Small GPTs on TinyStories, 500-token BPE, context 128, AdamW, learning rate 3e-3, batch 32, 5,000 steps. Widths 64 (about 0.32M to 0.37M parameters) and 128 (about 1.13M). Blocks: A = attention plus feed-forward, M = feed-forward only, sizes matched. Control: the plain all-A model of the same size (AAAAA for the 0.32M and 1.13M patterns, AAAAAA for the 0.37M ones). 10 or 11 seeds per pattern. Gap = final validation loss minus the plain model's (positive is worse), ± 2 standard errors.

## Result
| Pattern | Width | Control | Gap | Worse in |
| --- | --- | --- | --- | --- |
| AMAMAM | 64 | AAAAA | +0.034 ± 0.013 | 10 of 10 seeds |
| AMAMAMA | 64 | AAAAAA | +0.012 ± 0.010 | 9 of 11 |
| AAAAMMM | 64 | AAAAAA | +0.029 ± 0.008 | 11 of 11 |
| AMAMAM | 128 | AAAAA | +0.012 ± 0.006 | 9 of 10 |

Every pattern with less attention lost, outside the ± 2 SE band. Feed-forward-heavy patterns were fastest per step.

## Scope
Tiny models (0.32M to 1.13M parameters), TinyStories, 128-token context, 5,000 steps, one learning rate for every pattern; bigger models not tested. Speed: only the ranking holds, because some runs shared the machine with other work.

## What would change this
A pattern with less attention matching or beating the plain model at larger size, longer context, more steps, or a learning rate tuned per pattern.

## Links
- Code: [`train_gpt.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/train_gpt.py)
- Data: final losses of every run, both widths, in [`exp/summary_arch.csv`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/exp/summary_arch.csv); width-128 training logs in [`exp/d128_*`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp).
