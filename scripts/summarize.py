"""Summarize BEDTools -wao BED4 x BED4 output by eligible allele and size bin."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path


def summarize(manifest, query, pairs, mode, out):
    with open(query) as f:
        hits = {row[3]: [] for row in csv.reader(f, delimiter="\t")}
    with open(pairs) as f:
        for cols in csv.reader(f, delimiter="\t"):
            if int(cols[8]) > 0:
                hits[cols[3]].append(cols[7])
    by_group = defaultdict(list)
    with open(manifest) as f, (out / "per_allele.tsv").open("w") as single:
        single.write("allele_id\tn_pairs\tfeature_ids_json\n")
        for row in csv.DictReader(f, delimiter="\t"):
            aid = row["allele_id"]
            if aid in hits:
                group = (row["type"], row["size_bin"], row["geometry"])
                by_group[group].append(len(hits[aid]))
                single.write(f"{aid}\t{len(hits[aid])}\t{json.dumps(hits[aid], ensure_ascii=False)}\n")
    with (out / "summary.tsv").open("w") as f:
        f.write("mode\ttype\tsize_bin\tgeometry\tn_eligible\tn_hit\tpct_hit\tn_pairs\n")
        for group, counts in sorted(by_group.items()):
            n_hit = sum(n > 0 for n in counts)
            vals = (mode, *group, len(counts), n_hit, f"{100 * n_hit / len(counts):.3f}", sum(counts))
            f.write("\t".join(map(str, vals)) + "\n")


if __name__ == "__main__":
    summarize(*sys.argv[1:5], Path(sys.argv[5]))
