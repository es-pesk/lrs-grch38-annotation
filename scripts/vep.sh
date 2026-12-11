#!/usr/bin/env bash
# Run in the VEP environment. Paths in the configuration must be visible there.
set -euo pipefail
if [[ $# != 3 ]]; then
    echo "Usage: vep.sh config/local.env routed/vep.vcf output.vcf" >&2
    exit 2
fi
source "$1"
input=$2
output=$3
[[ "$ASSEMBLY" == GRCh38 && -r "$input" && ! -e "$output" ]]
for path in "$FASTA" "$FASTA.fai" "$VEP_PLUGINS/REVEL.pm" "$VEP_PLUGINS/SpliceAI.pm"             "$REVEL" "$SPLICE_SNV" "$SPLICE_INDEL" "$CLINVAR"; do
    [[ -r "$path" ]] || { echo "Missing resource: $path" >&2; exit 1; }
done
for path in "$REVEL" "$SPLICE_SNV" "$SPLICE_INDEL" "$CLINVAR"; do
    [[ -r "$path.tbi" ]] || { echo "Missing tabix index: $path.tbi" >&2; exit 1; }
done
mkdir -p "$(dirname "$output")"
tmp=$(mktemp -d "$(dirname "$output")/.vep.XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
vep --input_file "$input" --format vcf --vcf --output_file "$tmp/annotated.vcf" \
    --cache --offline --assembly "$ASSEMBLY" --species homo_sapiens --cache_version "$VEP_RELEASE" \
    --dir_cache "$VEP_CACHE" --dir_plugins "$VEP_PLUGINS" --fasta "$FASTA" \
    --symbol --mane --canonical --biotype --hgvs --numbers --allele_number --variant_class \
    --check_existing --af_gnomade --af_gnomadg --no_stats --safe \
    --plugin "REVEL,file=$REVEL" --plugin "SpliceAI,snv=$SPLICE_SNV,indel=$SPLICE_INDEL,split_output=1" \
    --custom "file=$CLINVAR,short_name=ClinVar,format=vcf,type=exact,coords=0,fields=CLNSIG%CLNREVSTAT%CLNDN"
mv "$tmp/annotated.vcf" "$output"
