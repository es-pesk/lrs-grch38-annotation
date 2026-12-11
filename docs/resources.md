# Ресурсы GRCh38 и примеры реализаций

Данные большого объёма загружаются с сайтов поставщиков. Зафиксируйте релиз и сборку каждого локального файла. Для аллельных баз проверьте, относятся ли численные поля к ALT, записи или популяции; для интервалов проверьте систему координат.

## Минимальный набор

| Ресурс | Использование | Источник |
|---|---|---|
| Ensembl VEP + MANE | Ген, транскрипт, белковое последствие, HGVS; MANE Select и Plus Clinical | [VEP](https://www.ensembl.org/info/docs/tools/vep/index.html) · [McLaren et al.](https://doi.org/10.1186/s13059-016-0974-4) |
| SpliceAI | Предсказание появления и потери донорных/акцепторных сайтов | [Плагин релиза 115](https://github.com/Ensembl/VEP_plugins/blob/release/115/SpliceAI.pm) · [Оценки, охват и условия](https://github.com/Illumina/SpliceAI) |
| REVEL | Оценки для миссенс-SNV с сопоставлением по транскрипту | [Плагин релиза 115](https://github.com/Ensembl/VEP_plugins/blob/release/115/REVEL.pm) · [Данные](https://sites.google.com/site/revelgenomics/downloads) |
| ClinVar | Клиническая значимость аллеля, состояние и уровень экспертной проверки | [VCF GRCh38](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/) |
| gnomAD | Популяционные частоты; отдельный sites VCF для зафиксированной версии с AC/AN | [Файлы релизов](https://gnomad.broadinstitute.org/downloads) |
| Ensembl GFF3 + bcftools csq | Гаплотипные последствия для кодирующих транскриптов | [Ensembl GFF3](https://ftp.ensembl.org/pub/release-115/gff3/homo_sapiens/) · [csq](https://samtools.github.io/bcftools/howtos/csq-calling.html) |
| AnnotSV | Структурные варианты и затронутые гены | [Код](https://github.com/lgmgeo/AnnotSV) · [Geoffroy et al.](https://doi.org/10.1093/bioinformatics/bty304) |
| GENCODE GTF | Гены, экзоны, CDS, UTR | [Человеческие релизы](https://www.gencodegenes.org/human/) |
| ENCODE SCREEN и GIAB stratifications | Регуляторные элементы и технически сложные участки (повторы, низкая сложность, сегментные дупликации) | [SCREEN](https://screen.wenglab.org/) · [GIAB](https://github.com/genome-in-a-bottle/genome-stratifications) |
| gnomAD SV / dbVar | Каталоги интервалов GRCh38 для сравнения SV соответствующего типа | [gnomAD SV](https://gnomad.broadinstitute.org/news/2023-11-v4-structural-variants) · [dbVar](https://www.ncbi.nlm.nih.gov/dbvar/content/ftp_manifest/) |
| BEDTools | Геометрические пересечения, списки совпадений, реципрокный порог | [intersect](https://bedtools.readthedocs.io/en/stable/content/tools/intersect.html) · [map](https://bedtools.readthedocs.io/en/stable/content/tools/map.html) |

## Дополнительные направления

| Задача | Ресурс |
|---|---|
| Проверка уверенности в предсказанной потере функции / оценка критерия PVS1 | [LOFTEE, GRCh38](https://github.com/konradjk/loftee/tree/grch38) · [AutoPVS1](https://pubmed.ncbi.nlm.nih.gov/32442321/) |
| Ранжирование кодирующих и некодирующих вариантов | [CADD](https://cadd.gs.washington.edu/download) |
| Автоматизация интерпретации критериев ACMG/AMP и спецификации по генам | [InterVar](https://pmc.ncbi.nlm.nih.gov/articles/PMC5294755/) · [ClinGen CSpec](https://cspec.genome.network/cspec/) |
| Связи ген — заболевание и клинически значимые вторичные находки | [GenCC](https://thegencc.org/) · [Gene2Phenotype](https://www.ebi.ac.uk/gene2phenotype/) · [ACMG Secondary Findings](https://www.ncbi.nlm.nih.gov/clinvar/docs/acmg/) |
| Герминальная предрасположенность к раку | [CPSR](https://sigven.github.io/cpsr/) |
| Фармакогеномика по генотипам пациента | [PharmCAT](https://pharmcat.org/) · [PAnno](https://pmc.ncbi.nlm.nih.gov/articles/PMC9909284/) |

## Примеры пайплайнов и методы

* Kitzler Lab публикует команду VEP с SpliceAI, REVEL, CADD и ClinVar. Этап фильтрации в их руководстве относится к своей задаче. Для статистики по всем аллелям обрабатывайте полный набор до фильтрации по последствиям. [Команды](https://kitzlerlab.github.io/WES-pipeline/variant-annotation.html)
* nf-core/raredisease поддерживает вход с уже вызванными вариантами; файлы для разных классов событий описаны в документации. [Версия 4.0.0](https://nf-co.re/raredisease/4.0.0/docs/usage)
* MOLGENIS VIP формирует аннотированный VCF и HTML-отчёт. AutoGVP объединяет подготовленные результаты классификаторов. [VIP](https://molgenis.github.io/vip/) · [AutoGVP](https://pmc.ncbi.nlm.nih.gov/articles/PMC10955249/)
* GIAB использует порог ≥50 bp для эталонного набора явных вставок и делеций. Представление сложного аллеля может влиять на размерные категории. [Zook et al., 2020](https://pubmed.ncbi.nlm.nih.gov/32541955/) · [Dunn et al., 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446017/)
