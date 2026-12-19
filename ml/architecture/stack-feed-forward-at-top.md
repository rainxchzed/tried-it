---
verdict: "No"
subject: ml
topic: architecture
also_searched_as:
  - where to put extra mlp layers in a transformer
  - feed-forward only layers at the end vs interleaved
  - layer order attention and feed-forward blocks
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: attention-vs-feed-forward-split
doi: 10.5281/zenodo.25401965
---

# Does stacking extra feed-forward layers at the top beat spreading them between attention layers?

## Setup
Small GPTs on TinyStories, 500-token BPE, context 128, AdamW, learning rate 3e-3, batch 32, 5,000 steps, width 64. Blocks: A = attention plus feed-forward, M = feed-forward only. AAAAMMM (extra feed-forward stacked at the top) against AMAMAMA (spread between attention layers): the same blocks in a different order, both about 0.37M parameters. 11 seeds each.

## Result
No: stacking the extra feed-forward layers at the top ends worse than spreading them between attention layers.

AAAAMMM ends higher than AMAMAMA by 0.017, more than the ± 2 standard errors of the difference (0.010), and AMAMAMA is better in 10 of 11 seeds. Both lose to the plain model ([record](trade-attention-for-feed-forward.md)).

| 0.37M (width 64), 11 seeds | Val loss ↓ |
| --- | --- |
| AAAAAA (baseline) | **1.925 ± 0.006** |
| AMAMAMA, feed-forward spread | 1.937 ± 0.008 |
| AAAAMMM, feed-forward stacked at the top | 1.954 ± 0.005 |

*Final validation loss after 5,000 steps, mean ± 2 standard errors over 11 seeds.*

## Scope
Tiny models (about 0.37M parameters, width 64), TinyStories, 128-token context, 5,000 steps, one learning rate for every pattern; bigger models not tested. Only this one pair of orderings was tested.

## What would change this
Stacking beating spreading at larger size, longer training, or with other block counts.

## Links
- Code: [`train_gpt.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/train_gpt.py)
- Data: final losses of every run in [`exp/summary_arch.csv`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/exp/summary_arch.csv).
