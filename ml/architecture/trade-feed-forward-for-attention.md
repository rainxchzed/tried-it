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
doi: 10.5281/zenodo.25401971
---

# At the same size, does trading feed-forward layers for attention layers help?

## Setup
Small GPTs on TinyStories, 500-token BPE, context 128, AdamW, learning rate 3e-3, batch 32, 5,000 steps. Widths 64 (about 0.32M to 0.37M parameters) and 128 (about 1.13M). Blocks: A = attention plus feed-forward, S = attention only, sizes matched. Control: the plain all-A model of the same size (AAAAA for the 0.32M and 1.13M patterns, AAAAAA for the 0.37M one). 10 seeds per pattern.

## Result
No: trading feed-forward layers for attention layers gives no measurable gain at either width.

| Size | Pattern | Val loss ↓ | Seeds better |
| --- | --- | --- | --- |
| 0.32M | AAAAA | 1.961 ± 0.011 | baseline |
| 0.32M | ASASASA | 1.955 ± 0.012 | 8 of 10 |
| 0.37M | AAAAAA | 1.925 ± 0.006 | baseline |
| 0.37M | ASSASSASSA | 1.917 ± 0.013 | 6 of 10 |
| 1.1M | AAAAA | 1.638 ± 0.003 | baseline |
| 1.1M | ASASASA | 1.639 ± 0.005 | 5 of 10 |

*Final validation loss after 5,000 steps, mean ± 2 standard errors over 10 or 11 seeds. Sizes: 0.32M and 0.37M at width 64, 1.1M at width 128. Baseline: the plain all-A model of the same size. Seeds better: compared seed by seed with the baseline.*

The differences, 0.006 and 0.008 lower at width 64 and 0.0003 higher at width 128, are all smaller than their ± 2 standard errors. Every attention-heavy pattern was slower per step than its plain model.

## Scope
Tiny models (0.32M to 1.13M parameters), TinyStories, 128-token context, 5,000 steps, one learning rate for every pattern; bigger models not tested. Speed: only the ranking holds, because some runs shared the machine with other work. At real scale, extra attention layers also mean a bigger KV cache.

## What would change this
A clear gain from extra attention at larger size, longer context (where attention may matter more), or a learning rate tuned per pattern.

## Links
- Code: [`train_gpt.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/train_gpt.py)
- Data: final losses of every run, both widths, in [`exp/summary_arch.csv`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/exp/summary_arch.csv); width-128 training logs in [`exp/d128_*`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp).
