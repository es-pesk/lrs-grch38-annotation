#!/usr/bin/env python3
"""Read GTF from stdin, select a feature type and emit BED4 using an attribute ID."""
import argparse
import re
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", help="e.g. exon, CDS, gene")
    parser.add_argument("attribute", help="e.g. exon_id, transcript_id, gene_id")
    args = parser.parse_args()
    pattern = re.compile(r'(?:^|;)\s*' + re.escape(args.attribute) + r'\s+"([^"]+)"')
    for num, line in enumerate(sys.stdin, 1):
        if line.startswith("#") or not line.strip():
            continue
        row = line.rstrip("\n").split("\t")
        if len(row) != 9:
            raise ValueError(f"GTF line {num}: expected 9 columns")
        if row[2] == args.feature:
            start, end = int(row[3]) - 1, int(row[4])
            match = pattern.search(row[8])
            if not match or start < 0 or end <= start:
                raise ValueError(f"GTF line {num}: missing ID or invalid coordinates")
            print(row[0], start, end, match[1], sep="\t")


if __name__ == "__main__":
    main()
