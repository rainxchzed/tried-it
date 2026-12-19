# Contributing

## Two ways to add a record

- **The form (easiest):** fill in the [new record form](https://github.com/rainxchzed/tried-it/issues/new?template=record.yml). No git needed.
- **A pull request:** see below.

## Pull request

Copy [`TEMPLATE.md`](TEMPLATE.md) to `ml/<topic>/<file>.md`, fill it in, and open the pull request. File name: the question in a few words, lowercase, with hyphens.

A check runs on every pull request; `python scripts/build_index.py --check` runs the same check locally (needs PyYAML). Topic pages are generated from the records and update automatically after merge, so don't edit them.

## What makes a record useful

- a control: the same setup without the idea;
- more than one seed or sample, and how many agree;
- the model sizes (parameters);
- code someone can rerun.

Show numbers the way papers do: the measured value of every variant, with the control as the first row (marked baseline), ↓ or ↑ in the column header, and one line in italics under the table saying only what was measured, on how many runs, and what ± means. Results go in the text above the table, never in that line. Say differences in words ("lower by 0.7"), not as bare signed numbers.

Keep it to about 250 words, not counting tables, the figure and links.

## Figures

A record may have one figure. Save it next to the record as `<file>.svg` (a PNG only when SVG isn't possible), with an optional `<file>-dark.svg` for dark mode, each under 100 KB. Add it as one Markdown image on its own line in the Result section, with alt text that states what the figure shows. The check fails on more than one image, empty alt text, a missing file or a file over 100 KB.

## Someone else's published result

Welcome if it comes with code or enough detail to rerun. The original authors go in `authors`, you in `added_by`, and the original under Links.

## Problem pages

A problem page states one goal and lists everything tried for it. If your record fits one, name it in `problem:`; the maintainer adds it to the page.

## After you submit

The maintainer reviews it. A form submission is turned into a record file that credits you in `added_by`.

## Found a mistake?

Use the [correction form](https://github.com/rainxchzed/tried-it/issues/new?template=correction.yml), or the "Report a mistake" link on the record's page. Say which record, quote what is wrong, and give what it should say and how you know. An author of the record can also fix it in a pull request.

A correction fixes what was recorded wrong. A new experiment that disagrees with a record is a new record: both stay, linked to each other.

The maintainer reviews every correction. A typo or wording fix only changes the page. A changed number or verdict also makes a new version of the record on Zenodo, under the same DOI; the earlier version stays there, so anyone who cited it can see what changed.

## DOIs

After merge, the bot mints a DOI on Zenodo for each new record and writes it into the record's `doi:`. The DOI always points to the latest version; a specific version's DOI is on its Zenodo page. Never add or change `doi` yourself: the check fails a pull request that does.

Edits after a DOI: typo fixes stay on GitHub. A change to a number or the verdict makes a new Zenodo version, which the maintainer publishes after merging the change (`python scripts/mint_dois.py --new-version <record>`).

## Rules

- One question per record.
- A published record's path never changes.
- Records that disagree both stay, linked to each other.
