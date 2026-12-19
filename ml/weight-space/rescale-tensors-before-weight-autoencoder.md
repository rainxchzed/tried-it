---
verdict: "Mixed"
subject: ml
topic: weight-space
also_searched_as:
  - normalize weights before encoding with theta
  - per-tensor scaling before a weight space autoencoder
  - does prescaling weights improve theta reconstruction
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does rescaling each tensor before a weight autoencoder, and undoing it after, reduce round-trip damage?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip. Before encoding, every tensor is rescaled to a target standard deviation; after decoding, the scale is undone. One stored number per tensor. Small GPTs (1.1M parameters, width 128, three layouts, 10 seeds each) trained on TinyStories, and 5 ViT-S models (21.3M parameters) from Theta's own CIFAR-10 evaluation set. One RTX 3060 laptop GPU. Control: the plain round trip of the same model.

## Result
Mixed: rescaling every tensor to std 0.3 removes 39 to 51% of the damage in all three small-GPT layouts, every model better, but ViT-S accuracy drops.

| Layout | Baseline ↓ | Rescaled to 0.3 ↓ | Damage removed |
| --- | --- | --- | --- |
| Standard | 3.86 ± 0.08 | **2.83 ± 0.07** | 46% |
| Attention-heavy | 3.78 ± 0.09 | **2.68 ± 0.07** | 51% |
| FFN-heavy | 4.20 ± 0.13 | **3.20 ± 0.12** | 39% |

*Validation loss after one round trip, mean ± 2 standard errors over 10 models per layout. Baseline: the plain round trip; the original models score 1.64 to 1.65. Damage removed: the share of the round trip's rise in loss that rescaling takes away.*

Targets from 0.2 to 0.5 work about equally; a target of 0.02 makes every model worse. Scaling only the LayerNorms (x4) removes 8 to 10%.

![Line chart of the share of round-trip damage removed against the standard deviation every tensor is rescaled to (log scale, 0.02 to 1), one line per layout: all three make the damage worse at 0.02, remove the most between 0.2 and 0.5, and less at 1; a dashed line marks rescaling only the LayerNorms (x4).](rescale-tensors-before-weight-autoencoder.svg)

The gain survives latent refinement. Rescaled is better in all 10 models at both points, and the difference shrinks from 1.03 to 0.71 but stays large:

| Standard layout, 10 models | Round trip ↓ | After 100 refinement steps ↓ |
| --- | --- | --- |
| Not rescaled (baseline) | 3.86 ± 0.08 | 2.83 ± 0.07 |
| Rescaled to std 0.3 | **2.83 ± 0.07** | **2.11 ± 0.04** |

*Validation loss on 100 batches, mean ± 2 standard errors.*

ViT-S: does not hold. Every rescaling scheme lowers accuracy below the plain round trip ([record](rescale-weights-before-theta-vit.md)).

## Scope
Holds on 1.1M-parameter GPTs, all three layouts. Fails on Theta's 21.3M-parameter ViT-S benchmark, for reasons not yet known. Bigger language models and other Theta sizes not tested.

## What would change this
A target that helps the ViT models, or the GPT gain disappearing on larger language models.

## Links
- Code: [`theta_rescale.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/theta_rescale.py) (helper), [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
