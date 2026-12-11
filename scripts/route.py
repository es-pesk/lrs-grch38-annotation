#!/usr/bin/env python3
"""Route a normalized, biallelic VCF and describe each ALT's reference geometry."""
import argparse
import csv
import gzip
import re
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass
class Allele:
    kind: str
    size: int | None
    route: str
    geometry: str = "none"
    start: int | None = None
    end: int | None = None


def size_bin(n):
    if n is None:
        return "unknown"
    return "lt50" if n < 50 else "ge50"


def classify(pos, ref, alt, info):
    if alt in {".", "*", "<*>", "<NON_REF>"}:
        return Allele("NO_INDEPENDENT_ALT", None, "review")
    if "[" in alt or "]" in alt or alt.startswith(".") or alt.endswith("."):
        return Allele("BND", None, "sv", "local_bnd_anchor", pos - 1, pos)
    if alt.startswith("<") and alt.endswith(">"):
        kind = alt[1:-1].split(":")[0]
        if kind == "BND":
            return Allele(kind, None, "sv", "local_bnd_anchor", pos - 1, pos)
        if kind not in {"DEL", "INS", "DUP", "INV", "CNV"}:
            return Allele(kind, None, "review")
        svlen = info.get("SVLEN", ".")
        n = abs(int(svlen)) if re.fullmatch(r"[+-]?\d+", svlen) else None
        if n == 0:
            n = None
        if kind == "INS":
            return Allele(kind, n, "sv", "left_anchor", pos - 1, pos)
        end = info.get("END", ".")
        # SVLEN is allele specific. Legacy END may describe a whole VCF record.
        if n is None and end.isdigit() and int(end) > pos:
            n = int(end) - pos
        if n is None:
            return Allele(kind, None, "review")
        return Allele(kind, n, "sv", "span", pos, pos + n)

    declared = info.get("SVTYPE", "").split(":")[0]
    # Flycatcher also uses BND for sequence-resolved local replacements.
    # Bracket, single-breakend and symbolic ALTs were handled above.
    flycatcher_replace = declared == "BND" and info.get("GVTYPE") == "REPLACE"
    if declared in {"DUP", "INV", "CNV", "BND"} and not flycatcher_replace:
        return classify(pos, ref, f"<{declared}>", info)
    ref, alt = ref.upper(), alt.upper()
    if not re.fullmatch("[ACGTN]+", ref) or not re.fullmatch("[ACGTN]+", alt) or ref == alt:
        return Allele("UNRESOLVED", None, "review")
    prefix = 0
    while prefix < min(len(ref), len(alt)) and ref[prefix] == alt[prefix]:
        prefix += 1
    r, a = len(ref) - prefix, len(alt) - prefix
    while r and a and ref[prefix + r - 1] == alt[prefix + a - 1]:
        r -= 1
        a -= 1
    start = pos - 1 + prefix
    if r == 0:
        # The boundary before the first reference base has only a right flank.
        anchor = max(0, start - 1)
        return Allele("INS", a, "sv" if a >= 50 else "vep",
                      "left_anchor" if start else "right_anchor", anchor, anchor + 1)
    if a == 0:
        return Allele("DEL", r, "sv" if r >= 50 else "vep", "span", start, start + r)
    kind = ("SNV" if r == 1 else "MNV") if r == a else "DELINS"
    return Allele(kind, max(r, a), "vep", "span", start, start + r)


def run(input_path, destination, input_group=None, annotsv_bed=False):
    if annotsv_bed and not input_group:
        raise ValueError("--annotsv-bed requires --intervals-for")
    if destination.exists():
        raise FileExistsError(f"Output already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    opener = gzip.open if input_path.suffix == ".gz" else open
    with TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp) / "results"
        stage.mkdir()
        with ExitStack() as stack:
            source = stack.enter_context(opener(input_path, "rt", encoding="utf-8"))
            outputs = {k: stack.enter_context((stage / f"{k}.vcf").open("w"))
                       for k in (() if input_group else ("vep", "sv", "review"))}
            manifest = csv.writer(stack.enter_context((stage / "alleles.tsv").open("w")), delimiter="\t", lineterminator="\n")
            manifest.writerow(("allele_id", "chrom", "pos", "source_id", "ref", "alt", "type",
                               "size_bp", "size_bin", "route", "geometry", "start0", "end0"))
            bed = stack.enter_context((stage / "alleles.bed").open("w"))
            sv = stack.enter_context((stage / "annotsv.bed").open("w")) if annotsv_bed else None
            header = False
            count = 0
            for line in source:
                if line.startswith("#"):
                    if outputs and line.startswith("##INFO=<ID=LRS_AID,"):
                        raise ValueError("Input already defines LRS_AID")
                    if line.startswith("#CHROM\t"):
                        header = True
                        if sv is not None:
                            vcf_columns = line.rstrip("\r\n").split("\t")
                            extra = (["VCF_FORMAT"] + ["sample_" + s for s in vcf_columns[9:]]
                                     if len(vcf_columns) > 8 else [])
                            sv.write("\t".join(["#Chrom", "Start", "End", "SV_type", "LRS_allele_id",
                                                "LRS_type", "LRS_geometry", "LRS_size_bp", "VCF_POS",
                                                "VCF_ID", "REF", "ALT", "VCF_QUAL", "VCF_FILTER",
                                                "VCF_INFO", *extra]) + "\n")
                        for f in outputs.values():
                            f.write('##INFO=<ID=LRS_AID,Number=1,Type=String,Description="Allele key for this run">\n')
                    for f in outputs.values():
                        f.write(line)
                    continue
                fields = line.rstrip("\n").split("\t")
                if not header or len(fields) < 8:
                    raise ValueError("Expected text VCF with header and at least eight fields")
                chrom, pos, orig_id, ref, alt = fields[:5]
                if "," in alt:
                    raise ValueError(f"{chrom}:{pos}: expected one ALT per record for interval preparation")
                count += 1
                aid = f"{input_group}_a{count:09d}" if input_group else f"a{count:09d}"
                info = dict(item.split("=", 1) for item in fields[7].split(";") if "=" in item)
                if int(pos) < 1:
                    allele = Allele("TELOMERE", None, "review")
                else:
                    allele = classify(int(pos), ref, alt, info)
                if outputs:
                    fields[7] = ("" if fields[7] == "." else fields[7] + ";") + "LRS_AID=" + aid
                    outputs[allele.route].write("\t".join(fields) + "\n")
                manifest.writerow((aid, chrom, pos, orig_id, ref, alt, allele.kind,
                                   allele.size if allele.size is not None else ".", input_group or size_bin(allele.size),
                                   "." if input_group else allele.route, allele.geometry,
                                   allele.start if allele.start is not None else ".",
                                   allele.end if allele.end is not None else "."))
                if allele.start is not None:
                    bed.write(f"{chrom}\t{allele.start}\t{allele.end}\t{aid}\n")
                    if sv is not None:
                        # AnnotSV's type normalizer matches "del" inside DELINS.
                        # Only expose documented BED event types to that classifier.
                        svtype = allele.kind if allele.kind in {"DEL", "DUP", "INS", "INV", "BND"} else "NA"
                        size = "." if allele.size is None else str(allele.size)
                        sv.write("\t".join([chrom, str(allele.start), str(allele.end), svtype, aid,
                                           allele.kind, allele.geometry, size, *fields[1:]]) + "\n")
            if not header:
                raise ValueError("Missing #CHROM header")
        stage.rename(destination)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("vcf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--intervals-for", choices=("small", "large"), metavar="GROUP",
                   help="Write only allele metadata and BED4 for an existing small or large input group.")
    p.add_argument("--annotsv-bed", action="store_true",
                   help="Also write AnnotSV BED input with identical coordinates and original VCF fields.")
    args = p.parse_args()
    if args.annotsv_bed and not args.intervals_for:
        p.error("--annotsv-bed requires --intervals-for")
    run(args.vcf, args.output, args.intervals_for, args.annotsv_bed)
