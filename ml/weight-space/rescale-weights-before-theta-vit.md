---
verdict: "No"
subject: ml
topic: weight-space
also_searched_as:
  - theta weight autoencoder vision transformer rescaling
  - prescale vit weights before theta
  - does weight normalization help theta on cifar-10
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does rescaling weights before Theta help ViT models?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip. 5 ViT-S models (21.3M parameters) from Theta's own CIFAR-10 evaluation set, scored on the 10,000 test images. Weights rescaled before encoding, the scale undone after decoding. Control: the plain round trip. One RTX 3060 laptop GPU.

## Result
| Variant | Accuracy | Models |
| --- | --- | --- |
| Original | 85.3% | 5 |
| Plain round trip (control) | 34.7% | 5 |
| One scale per tensor, std 0.2 to 0.5 | 14.9 to 16.1% | 5 |
| One scale per row, std 0.3 | 14.0% | 5 |
| One scale per tensor, std 0.03, close to the ViT's own median spread (plain round trip of these 3 models: 34.0%) | 14.7% | 3 |

Every rescaling lowers accuracy further. Collapse exists here too (6,475 of 41,968 rows, about 15%), but putting back the collapsed rows (14% of the weights) removes 24% ± 5% of the damage, against 14% ± 3% for the same number of random rows. Collapsed rows better in 4 of 5 models. ± is 2 standard errors.

## Scope
ViT-S only (21.3M parameters), one dataset, Theta-200M only; other ViT sizes not tested. The same rescaling helps 1.1M-parameter GPTs ([record](rescale-tensors-before-weight-autoencoder.md)). Why rescaling hurts here is not known.

## What would change this
A rescaling scheme that raises ViT accuracy above the plain round trip.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
