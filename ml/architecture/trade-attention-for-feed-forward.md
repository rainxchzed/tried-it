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
doi: 10.5281/zenodo.25401967
---

# At the same size, does trading attention layers for feed-forward layers help a small GPT?

## Setup
Small GPTs on TinyStories, 500-token BPE, context 128, AdamW, learning rate 3e-3, batch 32, 5,000 steps. Widths 64 (about 0.32M to 0.37M parameters) and 128 (about 1.13M). Blocks: A = attention plus feed-forward, M = feed-forward only, sizes matched. Control: the plain all-A model of the same size (AAAAA for the 0.32M and 1.13M patterns, AAAAAA for the 0.37M ones). 10 or 11 seeds per pattern.

## Result
No: at every size tested, the patterns with less attention end with a higher validation loss than the plain model of the same size.

| Size | Pattern | Val loss ↓ | Seeds worse |
| --- | --- | --- | --- |
| 0.32M | AAAAA | **1.961 ± 0.011** | baseline |
| 0.32M | AMAMAM | 1.995 ± 0.006 | 10 of 10 |
| 0.37M | AAAAAA | **1.925 ± 0.006** | baseline |
| 0.37M | AMAMAMA | 1.937 ± 0.008 | 9 of 11 |
| 0.37M | AAAAMMM | 1.954 ± 0.005 | 11 of 11 |
| 1.1M | AAAAA | **1.638 ± 0.003** | baseline |
| 1.1M | AMAMAM | 1.650 ± 0.005 | 9 of 10 |

*Final validation loss after 5,000 steps, mean ± 2 standard errors over 10 or 11 seeds. Sizes: 0.32M and 0.37M at width 64, 1.1M at width 128. Baseline: the plain all-A model of the same size. Seeds worse: compared seed by seed with the baseline.*

Each pattern ends higher than its plain model, by 0.034, 0.012, 0.029 and 0.012, more than the ± 2 standard errors of each difference. Feed-forward-heavy patterns were fastest per step.

## Scope
Tiny models (0.32M to 1.13M parameters), TinyStories, 128-token context, 5,000 steps, one learning rate for every pattern; bigger models not tested. Speed: only the ranking holds, because some runs shared the machine with other work.

## What would change this
A pattern with less attention matching or beating the plain model at larger size, longer context, more steps, or a learning rate tuned per pattern.

## Links
- Code: [`train_gpt.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/train_gpt.py)
- Data: final losses of every run, both widths, in [`exp/summary_arch.csv`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/exp/summary_arch.csv); width-128 training logs in [`exp/d128_*`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp).
