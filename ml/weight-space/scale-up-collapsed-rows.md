---
verdict: "Mixed"
subject: ml
topic: weight-space
also_searched_as:
  - fix theta collapse by scaling up the collapsed rows
  - targeted prescaling of zeroed rows before a second encode
  - two-pass theta round trip
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does scaling up only the rows that collapsed in a first round trip help?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder). The rows that collapse in a first round trip are scaled up (x2, x4, x8) before a second one; the scale is undone after decoding. Small GPTs (1.1M parameters, width 128, standard layout, 10 models) trained on TinyStories; 5 ViT-S models (21.3M parameters) from Theta's CIFAR-10 evaluation set. One RTX 3060 laptop GPU. Control: the plain round trip of the same model.

## Result
Mixed: on the GPTs, x2 removes 8% of the damage (8 of 10 models better), x4 removes 2% and x8 adds 10%; on the ViT, every scale lowers accuracy.

| Collapsed rows scaled by | GPT val loss ↓ | GPT models better | ViT-S accuracy ↑ |
| --- | --- | --- | --- |
| None (baseline) | 3.86 ± 0.08 | | **34.7 ± 4.2%** |
| x2 | **3.67 ± 0.06** | 8 of 10 | 29.8 ± 2.4% |
| x4 | 3.80 ± 0.09 | 6 of 10 | 25.7 ± 2.2% |
| x8 | 4.08 ± 0.11 | 1 of 10 | 18.1 ± 2.6% |

*After the second round trip, mean ± 2 standard errors. Baseline: the plain round trip. GPTs: 10 standard-layout models, original 1.64. ViT-S: 5 models, original 85.3%.*

GPT collapsed rows per model fall from 694 to 571 at x2 and are back at 680 and 691 at x4 and x8. On the ViT they rise, from 6,475 to 8,956, 10,916 and 16,160.

## Scope
1.1M-parameter GPTs in the standard layout and 21.3M-parameter ViT-S, Theta-200M only. Bigger models and scales below x2 not tried.

## What would change this
A scale or row selection that removes clearly more damage than the plain round trip on both model families.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
