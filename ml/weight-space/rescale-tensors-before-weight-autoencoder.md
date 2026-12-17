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
Mixed: rescaling every tensor to std 0.3 removes 39 to 51% of the damage on small GPTs, and all 10 models improve in each layout, but ViT-S accuracy drops.

| Layout | Val loss change | Damage removed | Models better |
| --- | --- | --- | --- |
| Standard | -1.03 ± 0.09 | 46% | 10 of 10 |
| Attention-heavy | -1.09 ± 0.08 | 51% | 10 of 10 |
| FFN-heavy | -1.00 ± 0.15 | 39% | 10 of 10 |

Targets 0.2 to 0.5 work about equally; 0.02 makes every model worse. Scaling only the LayerNorms (x4) removes 8 to 10%. ± is 2 standard errors.

![Line chart of the share of round-trip damage removed against the standard deviation every tensor is rescaled to (log scale, 0.02 to 1), one line per layout: all three make the damage worse at 0.02, remove the most between 0.2 and 0.5, and less at 1; a dashed line marks rescaling only the LayerNorms (x4).](rescale-tensors-before-weight-autoencoder.svg)

The gain survives latent refinement (standard layout, 10 models, validation loss on 100 batches):

| Stage | Rescaled | Not rescaled | Difference |
| --- | --- | --- | --- |
| Round trip | 2.83 | 3.86 | -1.03 ± 0.09 |
| After 100 refinement steps | 2.11 | 2.83 | -0.71 ± 0.07 |

10 of 10 models better at every stage. The gap shrinks with refinement but stays large.

ViT-S: does not hold. Every rescaling scheme lowers accuracy below the plain round trip ([record](rescale-weights-before-theta-vit.md)).

## Scope
Holds on 1.1M-parameter GPTs, all three layouts. Fails on Theta's 21.3M-parameter ViT-S benchmark, for reasons not yet known. Bigger language models and other Theta sizes not tested.

## What would change this
A target that helps the ViT models, or the GPT gain disappearing on larger language models.

## Links
- Code: [`theta_rescale.py`](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/theta_rescale.py) (helper), [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
