---
# One question per record, about 250 words, not counting tables, the figure and links. Replace each note below.
verdict: "Yes"                # Yes, No or Mixed: the answer to the title question
subject: ml
topic: architecture           # the folder the record sits in
also_searched_as:
  - another way to ask the question
  - a third way
run: 2026-12                  # year and month the experiment was run
authors:                      # who ran the experiment; for someone else's published result, its original authors
  - name:                     # Given Family (or Family, Given), or a GitHub handle
    orcid:                    # ORCID iD, like 0000-0002-1825-0097 (optional)
added_by:                     # your GitHub account
run_by: human                 # who ran the experiment: human or agent
problem:                      # an existing problem page it fits, from the topic's README (optional)
doi:                          # written by the bot after merge; never add or edit it by hand
---

# Does X help Y?

## Setup
Model or system and its size (parameters), data, seeds or samples, compute.

## Result
Start with the verdict and the answer in one sentence. Then the measured value of every variant, with the control (the same setup without the idea) as the first row, marked baseline. Put ↓ or ↑ in the column header. Under the table, one line in italics says only what was measured, on how many seeds or models (more than one), and what ± means; results go in the text above the table, never in that line. Say differences in words, such as "lower by 0.7", not as bare signed numbers.

Optional figure: one Markdown image on its own line here, `![what the figure shows](<file>.svg)`. The file sits next to the record (PNG only when SVG isn't possible), with an optional `<file>-dark.svg` for dark mode, each under 100 KB.

## Scope
Where it holds, including the model sizes tested. Where it doesn't, or wasn't tested (bigger or smaller models, other families).

## What would change this
The result or test that would overturn it.

## Links
- Code (required): code someone can rerun
- Data:
- Longer write-up:
- Builds on: papers or records; for someone else's published result, the original

## See also
Related or disagreeing records, if any.
