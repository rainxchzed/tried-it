---
verdict: "Yes"
subject: ml
topic: weight-space
also_searched_as:
  - does theta zero out small weight rows
  - weight autoencoder collapses low-variance rows
  - theta round trip rows rebuilt as zeros
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does Theta rebuild near-zero weight rows as zero, and how much damage does that cause?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip. Small GPTs (1.1M parameters, width 128, three layouts) trained on TinyStories. Collapsed: the rebuilt row keeps under half of the original (slope below 0.5). Damage: the rise in validation loss from the round trip. One RTX 3060 laptop GPU.

## Result
Rows with a spread below 0.10 collapse 99% of the time and rows above 0.20 almost never; in the standard layout, putting back exactly the collapsed rows removes 53% of the damage, against 10% for the same number of random rows.

![Line chart of the share of vectors rebuilt collapsed against the spread of the original vector: weight-matrix rows almost all collapse below a spread of 0.10 and almost none above 0.20; LayerNorm gains never collapse.](theta-collapses-near-zero-rows.svg)

In total 6,065 of 56,340 weight-matrix rows collapse (11%). LayerNorm gains vary as little but sit around 1, and none collapse (0 of 99).

| Spread | Collapsed |
| --- | --- |
| below 0.10 | 971 of 982 (99%) |
| 0.10 to 0.15 | 2,940 of 6,567 (45%) |
| 0.15 to 0.20 | 2,134 of 29,140 (7%) |
| above 0.20 | 20 of 19,651 (0.1%) |

*Weight-matrix rows of 9 models (3 per layout) after one round trip, by the standard deviation of their original values.*

Putting back exactly the collapsed rows beats putting back as many random rows in all 10 models of the standard layout:

| After one round trip | Val loss ↓ | Damage removed |
| --- | --- | --- |
| Plain round trip (baseline) | 3.86 ± 0.08 | |
| Collapsed rows put back (12% of the weights) | **2.67 ± 0.05** | 53% |
| As many random rows put back (10% of the weights) | 3.63 ± 0.05 | 10% |

*Validation loss after one round trip, standard layout, mean ± 2 standard errors over 10 models; the original models score 1.64.*

## Scope
1.1M-parameter GPTs; the put-back test covers the standard layout only. On Theta's 21.3M-parameter ViT-S benchmark collapse is a smaller part of the damage ([record](rescale-weights-before-theta-vit.md)). Bigger models and other Theta sizes not tested.

## What would change this
On another model family, putting back the collapsed rows removing no more damage than random rows.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
