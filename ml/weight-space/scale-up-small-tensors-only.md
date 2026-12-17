---
verdict: "No"
subject: ml
topic: weight-space
also_searched_as:
  - only scale up small tensors before theta
  - one-sided rescaling before a weight autoencoder
  - do large tensors need scaling down before encoding
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does scaling small tensors up, without scaling large ones down, work as well?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip, tensors rescaled to target standard deviation 0.3 as in the [per-tensor record](rescale-tensors-before-weight-autoencoder.md). Variant: only tensors smaller than the target are scaled up; larger ones are left as they are. Small GPTs (1.1M parameters, width 128, three layouts, 10 models each) trained on TinyStories. One RTX 3060 laptop GPU. Control: the plain round trip of the same model.

## Result
No: scaling up only the small tensors removes 8 to 14% of the round-trip damage, against 38 to 49% when large tensors are also scaled down.

Share of the round-trip damage removed:

| Layout | Small tensors up only | Also large tensors down |
| --- | --- | --- |
| Standard | 12% | 46% |
| Attention-heavy | 14% | 49% |
| FFN-heavy | 8% | 38% |

Scaling up only leaves about three times as many rows collapsed: 460 against 161 per model (standard layout, of 6,926 rows).

Both columns come from the same run. The main run in the [per-tensor record](rescale-tensors-before-weight-autoencoder.md) differs by at most 2 points.

## Scope
1.1M-parameter GPTs, target 0.3 only, Theta-200M only. Bigger models not tested.

## What would change this
A target at which one-sided scaling matches two-sided scaling.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
