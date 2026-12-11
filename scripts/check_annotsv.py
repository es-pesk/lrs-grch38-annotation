#!/usr/bin/env python3
"""Compare each AnnotSV full row with the exact BED allele submitted."""
import argparse
import csv
import sys
from pathlib import Path


def rows(path, required):
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        missing = required.difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: missing columns {', '.join(sorted(missing))}")
        yield from reader


def contig(chrom):
    chrom = chrom.removeprefix("chr")
    return "MT" if chrom == "M" else chrom


def check(bed, tsv):
    expected = {}
    seen = set()
    errors = 0
    labels = {"LRS_allele_id", "LRS_type", "SV_type"}
    for row in rows(bed, labels | {"#Chrom", "Start", "End"}):
        key = row["LRS_allele_id"]
        if key in expected:
            raise ValueError(f"{bed}: duplicate {key}")
        expected[key] = (contig(row["#Chrom"]), int(row["Start"]) + 1, int(row["End"]),
                         row["LRS_type"], row["SV_type"])
    for row in rows(tsv, labels | {"SV_chrom", "SV_start", "SV_end", "Annotation_mode"}):
        if row["Annotation_mode"] != "full":
            continue
        key = row["LRS_allele_id"]
        actual = (contig(row["SV_chrom"]), int(row["SV_start"]), int(row["SV_end"]),
                  row["LRS_type"], row["SV_type"])
        if actual != expected.get(key) or key in seen:
            print(f"{key}: full row {actual}, expected one row {expected.get(key)}", file=sys.stderr)
            errors += 1
        seen.add(key)
    for key in expected.keys() - seen:
        print(f"{key}: no full row", file=sys.stderr)
        errors += 1
    print(f"Submitted {len(expected)} alleles; observed {len(seen)} distinct full IDs; discrepancies {errors}")
    return errors == 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bed", type=Path)
    parser.add_argument("tsv", type=Path)
    args = parser.parse_args()
    csv.field_size_limit(sys.maxsize)
    raise SystemExit(0 if check(args.bed, args.tsv) else 1)
