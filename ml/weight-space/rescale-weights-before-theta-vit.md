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
No: every rescaling tried lowers ViT-S accuracy below the plain round trip. A target of 0.03, close to the ViT's own median spread, hurts as well: 14.7 ± 3.0% against 34.0 ± 7.0% for the plain round trip of the same 3 models.

| ViT-S, CIFAR-10 test set, 5 models | Accuracy ↑ |
| --- | --- |
| Original model | 85.3 ± 0.3% |
| Plain round trip (baseline) | **34.7 ± 4.2%** |
| One scale per tensor, std 0.2 | 14.9 ± 1.4% |
| One scale per tensor, std 0.3 | 16.0 ± 1.9% |
| One scale per tensor, std 0.5 | 16.1 ± 1.4% |
| One scale per row, std 0.3 | 14.0 ± 1.2% |

*Mean ± 2 standard errors over 5 models.*

Collapse exists here too: about 15% of the rows (6,475 of 41,968 per model). Putting back the collapsed rows (14% of the weights) raises accuracy to 47.1 ± 4.1%, against 41.7 ± 3.9% for as many random rows: 24% and 14% of the accuracy the round trip lost. Collapsed rows did better in 4 of 5 models.

## Scope
ViT-S only (21.3M parameters), one dataset, Theta-200M only; other ViT sizes not tested. The same rescaling helps 1.1M-parameter GPTs ([record](rescale-tensors-before-weight-autoencoder.md)). Why rescaling hurts here is not known.

## What would change this
A rescaling scheme that raises ViT accuracy above the plain round trip.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
