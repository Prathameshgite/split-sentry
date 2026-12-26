"""Find text shared by training and evaluation sets without printing it."""
import argparse
import csv
import sys
import unicodedata
from collections import defaultdict


def normalize(text):
    folded = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(folded.split())


def audit(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    if not {"split", "text", "label"} <= set(fields) or len(set(fields)) != len(fields):
        raise ValueError("Expected unique headers including split,text,label")

    groups = defaultdict(lambda: defaultdict(list))
    splits = set()
    for record, row in enumerate(reader, 1):
        if None in row or None in row.values():
            raise ValueError(f"Wrong column count at record {record}")
        split = row["split"].strip()
        key = normalize(row["text"])
        label = row["label"].strip()
        if split not in {"train", "test"} or not key or not label:
            raise ValueError(f"Invalid split or empty text/label at record {record}")
        splits.add(split)
        groups[key][split].append((record, label))
    if len(splits) != 2:
        raise ValueError("Include both train and test records")

    findings = []
    for group in groups.values():
        if len(group) != 2:
            continue
        labels = {label for rows in group.values() for _, label in rows}
        kind = "CONFLICT" if len(labels) > 1 else "OVERLAP"
        positions = [side + "=" + ",".join(str(i) for i, _ in group[side])
                     for side in ("train", "test")]
        findings.append(" ".join([kind, *positions]))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            findings = audit(stream)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    print(f"Shared text groups: {len(findings)}")
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
