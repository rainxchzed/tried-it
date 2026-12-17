---
verdict: "No"
subject: ml
topic: weight-space
also_searched_as:
  - pick per-tensor scale by theta reconstruction error
  - adaptive prescaling for a weight autoencoder
  - lower weight error but higher loss after theta round trip
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does choosing each tensor's rescaling target by its own reconstruction error help?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip. Each tensor is rescaled before encoding and the scale undone after decoding, as in the [fixed-target record](rescale-tensors-before-weight-autoencoder.md), but each tensor's target is chosen from a grid by the relative weight error that tensor gets back. Small GPTs (1.1M parameters, width 128, three layouts, 10 models each) trained on TinyStories. One RTX 3060 laptop GPU. Control: the plain round trip of the same model.

## Result
Damage grows by 61% (standard), 54% (attention-heavy) and 53% (FFN-heavy). Every model is worse: 0 of 10 better in each layout. Collapsed rows double: 1,322 against 694 per model in the plain round trip (standard layout, of 6,926 rows).

Weight error is not the same as damage: a target that rebuilds each tensor more closely can still hurt the model more.

## Scope
1.1M-parameter GPTs, Theta-200M only. Bigger models and other families not tested.

## What would change this
The same selection rule lowering damage on another model family.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
