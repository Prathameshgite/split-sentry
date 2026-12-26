# Split Sentry

Check a text classification dataset for train/test leakage before trusting a model score. A repeated example can make memorization look like generalization. Conflicting labels also flag examples that need annotation review.

## Run locally

Use Python 3.10 or later. No packages, accounts or network access are required. From this directory run

```sh
python -m unittest
python sentry.py demo.csv
```

The synthetic parcel support dataset deliberately fails the check with exit code 1.

```text
CONFLICT train=1 test=3
OVERLAP train=2 test=4
Shared text groups: 2
```

Record numbers start at 1 after the header. Quoted multiline fields count as one record. The first and third records ask the same question with different labels. Review the annotation, then keep each group in a single split and rerun evaluation. The tool never modifies the file.

## Check your data

Run `python sentry.py data.csv` with a UTF-8 CSV containing unique headers including `split` (train or test), `text` and `label`. Other columns are ignored. Both splits are required. Labels are case-sensitive after trimming. Reports use record numbers so text and labels stay out of normal output.

| Exit | Meaning |
| --- | --- |
| 0 | No shared text found |
| 1 | Shared text detected |
| 2 | Invalid input or unreadable file |

In CI, run this command before training and let a nonzero status stop the job.

## Limits

Matching uses Unicode NFKC normalization, case folding and whitespace collapsing. This can merge meaningful case differences. Punctuation remains significant. Paraphrases, source identity leakage, time leakage and duplicates confined to a single split are outside scope. The index lives in memory and grows with the dataset.
