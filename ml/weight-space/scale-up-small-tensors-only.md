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
No: scaling up only the small tensors removes 8 to 14% of the damage across the three layouts, against 38 to 49% when large tensors are also scaled down. By layout (standard, attention-heavy, FFN-heavy), up only removes 12, 14 and 8% of the damage, and up and down 46, 49 and 38%.

| Layout | Baseline ↓ | Up only ↓ | Up and down ↓ |
| --- | --- | --- | --- |
| Standard | 3.86 ± 0.08 | 3.57 ± 0.06 | **2.83 ± 0.06** |
| Attention-heavy | 3.78 ± 0.09 | 3.48 ± 0.07 | **2.73 ± 0.06** |
| FFN-heavy | 4.20 ± 0.13 | 3.99 ± 0.15 | **3.23 ± 0.13** |

*Validation loss after one round trip, mean ± 2 standard errors over 10 models per layout. Baseline: the plain round trip. Up only: tensors below std 0.3 scaled up to it, larger ones left alone. Up and down: every tensor to 0.3.*

Scaling up only leaves about three times as many rows collapsed: 460 against 161 per model (standard layout, of 6,926 rows).

Both variants come from the same run. The main run in the [per-tensor record](rescale-tensors-before-weight-autoencoder.md) differs by at most 2 points.

## Scope
1.1M-parameter GPTs, Theta-200M only; bigger models not tested. Holds at targets 0.2, 0.3 and 0.5 (same run). At 0.2 one-sided scaling removes 8/7/2% against 44/49/35% (standard/attention-heavy/FFN-heavy); at 0.5 the gap narrows to 37/39/34% against 44/46/40%. Targets above 0.5 not tested.

## What would change this
One-sided scaling, at any target, matching the best two-sided result in this run (46/49/38% at 0.3).

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
