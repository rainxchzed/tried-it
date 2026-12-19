---
verdict: "No"
subject: ml
topic: weight-space
also_searched_as:
  - match weight scale to what theta decodes from its prior
  - rescale weights to the weight autoencoder's training distribution
  - theta prior weight scale
run: 2026-12
authors:
  - name: Usmon Narzullaev
    orcid: 0009-0009-2634-4761
added_by: rainxchzed
run_by: human
problem: theta-round-trip-damage
---

# Does rescaling tensors to the scale Theta's prior decodes help?

## Setup
Theta-200M (WeightSpace Labs' weight autoencoder), one encode-decode round trip. Decoded from random latents, Theta's prior gives these GPTs' tensors a median 0.13 times their own spread. Each tensor is rescaled to that scale before encoding and back after decoding. Small GPTs (1.1M parameters, width 128, standard layout, 10 models) trained on TinyStories; ViT-S (21.3M parameters) on CIFAR-10, 3 models, where the prior is about 0.75 times the ViT's own spread. One RTX 3060 laptop GPU. Control: the plain round trip of the same model.

## Result
No: rescaling to the scale Theta's prior decodes makes the round trip worse on both model families. On the GPTs the damage grows by 49%, and no model is better (0 of 10).

| Variant | GPT val loss ↓ | ViT-S accuracy ↑ |
| --- | --- | --- |
| Plain round trip (baseline) | **3.86 ± 0.08** | **34.0 ± 7.0%** |
| Rescaled to the prior's scale | 4.94 ± 0.22 | 16.9 ± 1.7% |

*Mean ± 2 standard errors. GPTs: validation loss, 10 standard-layout models, original 1.64. ViT-S: CIFAR-10 test accuracy, 3 models, original 85.1%.*

Fewer GPT rows collapse than in the plain round trip (356 against 694 per model), yet the round trip is much worse.

## Scope
1.1M-parameter GPTs in the standard layout only; 3 ViT-S models (21.3M parameters). Theta-200M only; bigger models not tested.

## What would change this
Rescaling to the prior's scale lowering damage on some other model family.

## Links
- Code: [Study 1](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts)
- Data: [`exp/`](https://github.com/rainxchzed/nets-from-nets/tree/main/studies/01-theta-tiny-gpts/exp)
- Write-up: [README](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md), [FINDINGS](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/FINDINGS.md)
