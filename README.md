# Аннотация long-read вариантов человека · GRCh38

Репозиторий для герминальных LRS-вариантов из собственного BCF/VCF. Для запуска нужны два готовых файла GRCh38: малые варианты и крупные варианты. Выходы включают аннотации по транскриптам, структурным событиям и пересечениям с выбранными треками. Репозиторий содержит исходный код и ссылки на ресурсы. Базы и файлы образцов хранятся у пользователя.

| Вопрос | Инструмент | Результат |
|---|---|---|
| Что меняет конкретный аллель в гене, транскрипте или белке? | VEP, MANE, REVEL, SpliceAI, ClinVar и gnomAD | VCF с INFO/CSQ для каждого транскрипта |
| Каков совместный эффект нескольких изменений в одном гаплотипе? | bcftools csq на фазированных данных | INFO/BCSQ и привязка последствий к гаплотипам образца |
| Какие гены затрагивает структурный вариант или его брейкпоинт? | AnnotSV | Строки full для события и split для затронутых генов |
| В какие элементы разметки попал аллель и сколько вариантов имеют совпадения? | BEDTools | Пары аллель × фича, списки ID и статистика по типу и длине |

**Подготовка.** [Список программ, плагинов и файлов](docs/setup.md) · [каталог источников и публикаций](docs/resources.md) · [правила координат и подсчёта](docs/intervals.md).

## 1. Указать два входных файла

Запускайте команды из корня репозитория в одной Bash-сессии. Укажите ваши уже нормализованные файлы. Группу определяет входной файл: если в исходном отборе присутствуют события ровно 50 bp, они обрабатываются в той группе, куда уже попали.

```bash
set -euo pipefail
SMALL=/path/to/small_variants.bcf
LARGE=/path/to/large_variants.bcf
mkdir -p work results

# VCF и VCF.gz можно передавать напрямую. Для BCF меняем только формат.
if [[ "$SMALL" == *.bcf ]]; then
    bcftools view -Oz -o work/small.input.vcf.gz "$SMALL"
    SMALL=work/small.input.vcf.gz
fi
if [[ "$LARGE" == *.bcf ]]; then
    bcftools view -Oz -o work/large.input.vcf.gz "$LARGE"
    LARGE=work/large.input.vcf.gz
fi
```

<!--
Для исходных вызовов, требующих разбиения и нормализации, ранее использовался этот блок:
# FASTA=/path/to/GRCh38.fa
# bcftools norm -m -any --old-rec-tag ORIG -Ob -o work/split.bcf "$INPUT"
# bcftools norm -f "$FASTA" -c e -Ou work/split.bcf | bcftools sort -Oz -o work/normalized.vcf.gz
# INPUT=work/normalized.vcf.gz
-->

## 2. Запустить аннотацию

```bash
[[ -e config/local.env ]] || cp config/paths.example.env config/local.env
# Укажите локальные пути в config/local.env. Запустите в среде с VEP 115.
bash scripts/vep.sh config/local.env "$SMALL" results/vep.vcf

# Запускайте в среде с установленной AnnotSV и её базами GRCh38.
AnnotSV -SVinputFile "$LARGE" -genomeBuild GRCh38 -SVinputInfo 1 \
    -SVminSize 1 -annotationMode both -outputFile results/annotsv.tsv
```

VEP аннотирует аллели из файла малых вариантов. AnnotSV получает весь файл крупных вариантов. Параметр `-SVminSize 1` сохраняет отбор по вашему входу для записей с известной положительной длиной. Проверьте журнал и файл *unannotated* AnnotSV для типов событий, которые инструмент пропустил. Для статистики по событиям различайте строки full и split.

**Гаплотипный эффект.** Используйте исходные фазированные записи одного образца в пределах подтверждённого фазового блока. [Подготовка и вызов bcftools csq](docs/phasing.md). Сохраняйте таблицу последствий на гаплотип как отдельный результат.

## 3. Посчитать пересечения

Этот этап нужен только для статистики пересечений. Подготовьте BED4 и таблицу аллелей отдельно для каждого входа. Опция `--intervals-for` сохраняет метку исходной группы в колонке `size_bin`. Она создаёт только `alleles.tsv` и `alleles.bed`. Для этого шага требуется один ALT на запись. Входной трек разметки — BED4 без заголовка; четвёртая колонка содержит ID фичи.

```bash
python3 scripts/route.py --intervals-for small "$SMALL" work/small_intervals
python3 scripts/route.py --intervals-for large "$LARGE" work/large_intervals

gzip -dc /path/to/gencode.annotation.gtf.gz | python3 scripts/gtf_bed.py exon exon_id > work/exons.bed
bash scripts/overlaps.sh work/small_intervals work/exons.bed any results/small_exons
bash scripts/overlaps.sh work/large_intervals work/exons.bed any results/large_exons

# Каталог B заранее ограничьте делециями GRCh38 и приведите к BED4.
bash scripts/overlaps.sh work/large_intervals /path/to/catalog.deletions.bed recip:DEL results/large_del_catalog
```

* `pairs.tsv` — без заголовка, BED4 запроса + BED4 фичи + длина пересечения. Вариант без совпадений имеет длину пересечения 0.
* `per_allele.tsv` — одна строка на допустимый аллель, число пар и JSON-массив всех совпавших ID; пустой массив при нуле совпадений.
* `summary.tsv` — тип, размерная группа, геометрия, знаменатель, число аллелей с совпадением, процент и число пар. Имя каталога результата обозначает трек. Для отсутствующей в таблице группы с нулевым знаменателем процент неопределён. Повторяющиеся строки фич могут увеличить число пар. Один аллель входит в числитель группы один раз.

Полный список аллелей каждой группы, включая исключённые из пересечений, доступен в соответствующем `alleles.tsv`. Поля chrom, pos, ref, alt и source_id связывают строки с исходным файлом. Для уже существующего каталога результата задайте новое имя запуска.
