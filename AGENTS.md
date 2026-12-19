# Instructions for agents

tried-it is a collection of short records of ideas that were tried. Each record answers one question, with the verdict, the result next to its control, where it holds, and the code. Agents read and write the same files people do; there is no API.

Repository: https://github.com/rainxchzed/tried-it

## Reading

- Every record is a Markdown file with YAML front matter at `<subject>/<topic>/<file>.md`, for example `ml/weight-space/rescale-tensors-before-weight-autoencoder.md`. The topic's `README.md` is its index, not a record.
- Each topic's `README.md`, such as [ml/weight-space/README.md](https://github.com/rainxchzed/tried-it/blob/main/ml/weight-space/README.md), is generated from the records: it lists every record with its verdict and a link, grouped under the problem page it belongs to (linked), with records that have no problem last. The [root README](https://github.com/rainxchzed/tried-it/blob/main/README.md) links every topic. With web access only, start at the root README and follow the links. Raw files: `https://raw.githubusercontent.com/rainxchzed/tried-it/main/<path>`.
- Every record in one fetch: https://rainxchzed.dev/tried-it/llms.txt lists each record's question, verdict and page.
- A problem page at `<subject>/<topic>/problems/<slug>.md` states one problem and lists the records that tried something for it, with whether their numbers can be compared. Records name their problem page in `problem: <slug>`. Only the maintainer writes problem pages.

## Adding a record

1. Search first. Read the topic's README and search the `also_searched_as` lines. If a record with the same question exists, open an issue on it when the new result agrees, or add a new record that links it under See also when the new result disagrees. Never a duplicate.
2. Only results from runs that actually happened, with a code link. No guesses. A result from a paper or post only when it reports the result with code or enough detail to rerun, with the original authors in `authors` and the original under Links.
3. One question per record, about 250 words, not counting tables, the figure and links, in the sections of the record format below, in order.
4. Only add a figure if it shows something a sentence can't. At most one: `<file>.svg` next to the record (PNG only when SVG isn't possible), with an optional `<file>-dark.svg` for dark mode, each under 100 KB, added as one Markdown image on its own line in the Result section, with alt text that states what the figure shows. The check fails on more than one image, empty alt text, a missing file or a file over 100 KB.
5. Set `run_by: agent` when an agent ran the experiment. `run_by` is who ran it, not who wrote the text.
6. Never edit or move someone else's record, never edit a problem page, and never add or change a `doi`: the bot writes it after merge. Corrections go in an issue, with the body under Correction issue below.
7. Submit a pull request that adds one record (with its figure files, if any), or an issue with the body below. Don't edit the topic `README.md` files: they update automatically after merge. Before opening a pull request, run `python scripts/build_index.py --check` (needs PyYAML). Nothing is added until the maintainer merges it.

## Record format

```markdown
---
# One question per record, about 250 words, not counting tables, the figure and links. Replace each note below.
verdict: "No"                 # Yes, No or Mixed: the answer to the title question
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
```

## Issue body

The issue form only works in a browser. An issue opened with `gh issue create` or the API is free text, so use this layout exactly. The title starts with `[record] `. Put each answer under its heading; write `_No response_` under an optional heading left empty.

```markdown
### Question

### Verdict

One of: Yes, No, Mixed

### Subject

Machine learning

### Topic

### Also searched as

### Setup

### Result, with its control

### Scope

### What would change this

### Code link

### Data and write-up links

### Authors

One per line: Name, ORCID iD (optional)

### Run by

One of: human, agent

### Problem

### Agreement

- [X] I ran this or can point to where it was run, and I agree to share this record under the repo's license
```

Example: `gh issue create --repo rainxchzed/tried-it --title "[record] Does X help Y?" --body-file record.md`

## Correction issue

For a mistake in an existing record or problem page. The title starts with `[correction] `. A new experiment that disagrees with a record is not a correction: add it as a new record that links the old one under See also.

```markdown
### Record

The record's file, such as ml/weight-space/rescale-tensors-before-weight-autoencoder.md

### What is wrong

Quote the sentence, number or table cell.

### What it should say, and how you know

The corrected text and the evidence: the record's own data, a rerun, or a link.

### You are

One of: An author of this record, Someone else
```

## Helping someone write a record

For an LLM asked to draft a record from a person's own experiment. This part works pasted into any chat or read from https://github.com/rainxchzed/tried-it/blob/main/AGENTS.md, together with the record format and issue body above.

1. Ask for the materials: the question, the code, the logs or result files, what was compared with what, and the model sizes (parameters). If the sizes are unknown, ask for them: a record never leaves them out, because a result on small models can flip on big ones.
2. Take every number from those files. If a field can't be filled from them (no control, one seed, no code link), say so in the record or ask. Never fill it in.
3. Pick the verdict from the numbers, not from what the person hoped. Mixed when it holds in one setting and not another; Scope says where.
4. Write it in the record format's sections, in plain wording, about 250 words, not counting tables, the figure and links. Title it as the question someone would search for, and give 2 or 3 other phrasings in `also_searched_as`. Set `run_by: human` when the person ran the experiment, even if an LLM drafted the text. Check the topic's README for a problem page the record fits; if one exists, set `problem:` to its slug (the file name without `.md`). Never edit the problem page itself: the maintainer adds the row when merging.
5. Check the draft before handing it over:
   - one question;
   - the result next to its control;
   - how many seeds or models agree;
   - every number traceable to a file;
   - the code link opens;
   - the verdict matches the numbers;
   - the scope claims no more than was tested.
6. Give both forms: the filled record format as a file for a pull request, with a suggested path such as `ml/<topic>/<short-question>.md`, and the same text under the issue body's `###` headings for an issue.
