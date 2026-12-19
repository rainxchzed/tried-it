---
subject: ml
topic: weight-space
also_searched_as:
  - reduce weight autoencoder reconstruction damage
  - preprocess weights before encoding them with Theta-200M
  - why a weight autoencoder round trip hurts a small language model
---

# What reduces the damage when a weight autoencoder (Theta-200M) round-trips a small GPT?

One encode-decode round trip through Theta-200M loses about half of what a small GPT learned ([48% in the standard layout](https://github.com/rainxchzed/nets-from-nets/blob/main/studies/01-theta-tiny-gpts/README.md#1-round-trip)). The goal is to reduce that damage without retraining Theta.

## Tried

| Tried | Verdict | Effect on the damage, standard layout |
| --- | --- | --- |
| [Rescale every tensor to std 0.3](../rescale-tensors-before-weight-autoencoder.md) | Mixed | Removes 46% |
| [Scale up only, never down](../scale-up-small-tensors-only.md) | No | Removes 12% |
| [Scale up only the collapsed rows, x2](../scale-up-collapsed-rows.md) | Mixed | Removes 8% |
| [Target picked by weight error](../rescale-target-from-reconstruction-error.md) | No | Adds 61% |
| [Rescale to Theta's prior](../rescale-to-theta-prior-scale.md) | No | Adds 49% |

*Damage: the rise in validation loss from one round trip, 3.86 against 1.64 for the original models (10 standard-layout GPTs). Each row is compared with the plain round trip of the same models.*

## Comparable?

Yes. Every row uses the same 10 standard-layout GPTs (1.1M parameters) and the same damage measure: the rise in validation loss from the round trip, against the plain round trip.

**Why it happens:** Theta rebuilds near-zero rows as zero ([record](../theta-collapses-near-zero-rows.md)). Putting back exactly the collapsed rows removes 53% of the damage, an upper bound for any fix aimed at collapse.

**Where it doesn't hold:** on Theta's own ViT-S CIFAR-10 benchmark (21.3M parameters), every rescaling tried makes the round trip worse ([record](../rescale-weights-before-theta-vit.md)).
