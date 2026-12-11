#!/usr/bin/env bash
# Run from any directory. Input feature BED must have exactly four columns.
set -euo pipefail
if [[ $# != 4 ]]; then
    echo "Usage: overlaps.sh ROUTED_DIR FEATURES.bed any|recip:DEL|recip:DUP|recip:INV|recip:CNV NEW_OUTPUT_DIR" >&2
    exit 2
fi
route=$1
features=$2
mode=$3
out=$4
[[ -d "$route" && -r "$features" && ! -e "$out" ]]
command -v bedtools >/dev/null
mkdir -p "$(dirname "$out")"
tmp=$(mktemp -d "$(dirname "$out")/.overlaps.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
awk -F '\t' 'NF!=4 || $2 !~ /^[0-9]+$/ || $3 !~ /^[0-9]+$/ || $3+0 <= $2+0 || $4=="" || $4=="." {print "Invalid BED4 at line " NR > "/dev/stderr"; exit 1}' "$features"
opts=()
case "$mode" in
    any) cp "$route/alleles.bed" "$tmp/query.bed" ;;
    recip:DEL|recip:DUP|recip:INV|recip:CNV)
        # B is a catalog restricted by the caller to the same event class.
        awk -F '\t' -v OFS='\t' -v kind="${mode#recip:}" 'NR>1 && $7==kind && $11=="span" {print $2,$12,$13,$1}' "$route/alleles.tsv" > "$tmp/query.bed"
        opts=(-f 0.50 -r) ;;
    *) echo "Unknown mode: $mode" >&2; exit 2 ;;
esac
: > "$tmp/pairs.tsv"
if [[ -s "$tmp/query.bed" ]]; then
    if [[ -s "$features" ]]; then
        bedtools intersect -a "$tmp/query.bed" -b "$features" "${opts[@]}" -wao > "$tmp/pairs.tsv"
    else
        awk -v OFS='\t' '{print $0,".",-1,-1,".",0}' "$tmp/query.bed" > "$tmp/pairs.tsv"
    fi
fi
python3 "$(dirname "$0")/summarize.py" "$route/alleles.tsv" "$tmp/query.bed" "$tmp/pairs.tsv" "$mode" "$tmp"
mv -T "$tmp" "$out"
