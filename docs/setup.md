# Подготовка окружения и баз

Команды рассчитаны на Linux, Bash и GNU coreutils. Python-скриптам нужен Python 3.10+ без сторонних пакетов. Инструменты каждой ветки можно установить в отдельное окружение.

## Программы

* Для BCF, нормализации, фазированных последствий и индексации: bcftools, samtools, bgzip и tabix (HTSlib). Для сравнения интервалов: BEDTools 2.31.x. Например, `conda create -n lrs-core -c conda-forge -c bioconda python=3.11 bcftools samtools htslib bedtools=2.31`. [BCFtools](https://samtools.github.io/bcftools/bcftools.html) · [BEDTools](https://bedtools.readthedocs.io/en/stable/)
* Для транскриптов: Ensembl VEP, Human Ensembl offline cache GRCh38 и код плагинов одного релиза. В конфиге указан релиз 115, соответствующий разобранному примеру. Образ `ensemblorg/ensembl-vep:release_115.0` или локальная установка того же релиза. В контейнере смонтируйте вход, выход, скрипты и базы по путям, указанным в конфиге. Путь к каталогу плагинов должен содержать файлы REVEL.pm и SpliceAI.pm. [Установка и образы](https://www.ensembl.org/info/docs/tools/vep/script/vep_download.html) · [Архив кэшей релиза 115](https://ftp.ensembl.org/pub/release-115/variation/indexed_vep_cache/)
* Для SV: установить AnnotSV и набор аннотаций для человека. Соблюдайте программу установки и требования выбранного релиза. Проверьте конфигурацию используемых транскриптов (RefSeq или Ensembl) перед сопоставлением с VEP. [AnnotSV](https://github.com/lgmgeo/AnnotSV) · [Руководство](https://www.lbgi.fr/AnnotSV/Documentation/README.AnnotSV_latest.pdf)

### Использовать установленную копию AnnotSV

Если AnnotSV уже установлена, укажите её корень и добавьте каталог исполняемых файлов в текущую Bash-сессию. Например, для установки в соседнем каталоге `../tools/AnnotSV` выполните из корня репозитория:

```bash
ANNOTSV=$(cd ../tools/AnnotSV && pwd)
export ANNOTSV
test -x "$ANNOTSV/bin/AnnotSV"
export PATH="$ANNOTSV/bin:$PATH"
command -v AnnotSV
```

Для отдельно установленных баз добавьте к запуску AnnotSV параметр `-annotationsDir "/path/to/annotation-root"` и укажите корень набора аннотаций для человека. Доступность VEP и BEDTools проверяйте в соответствующем окружении командами `command -v vep` и `command -v bedtools`. Для контейнерного VEP выполните проверку внутри контейнера. [Параметры AnnotSV](https://www.lbgi.fr/AnnotSV/Documentation/README.AnnotSV_latest.pdf)

## Заполнить config/local.env

Для ветки VEP скопируйте шаблон командой `[[ -e config/local.env ]] || cp config/paths.example.env config/local.env` и заполните пути из таблицы. Ветки BEDTools и AnnotSV используют входы и параметры своих команд.

| Поле | Что подготовить |
|---|---|
| FASTA | Та же GRCh38 FASTA, что использовалась для вызова аллелей. Для несжатой FASTA создать индекс командой `samtools faidx /path/to/GRCh38.fa`. |
| VEP_CACHE | Корень распакованного кэша, содержащий каталог homo_sapiens/115_GRCh38. |
| VEP_PLUGINS | Каталог с модулями релиза 115. Они могут уже поставляться с образом. При необходимости получить код из ветки release/115 официального VEP_plugins. |
| SPLICE_SNV, SPLICE_INDEL | Два файла готовых оценок SpliceAI на hg38 в VCF.gz и два индекса .tbi. Для исходных bgzip-файлов: `tabix -p vcf file.vcf.gz`. Используйте согласованную пару raw или masked и запишите выбор. |
| REVEL | GRCh38 TSV.bgz с ID транскриптов. Для таблицы REVEL v1.3 сохранить заголовок с #, отфильтровать строки без grch38_pos, отсортировать по хромосоме и координате GRCh38, сжать bgzip и индексировать `tabix -s 1 -b 3 -e 3 file.tsv.gz`. Полная процедура приведена в документации плагина. |
| CLINVAR | Снимок GRCh38 ClinVar VCF.gz и соответствующий .tbi. Записать дату снимка. Сопоставление по аллелю. |

SpliceAI здесь извлекает готовые оценки. Классический набор Illumina охватывает замены одной базы, вставки 1 bp и делеции 1–4 bp в генах. Отсутствие оценки обозначает пропуск. Условия получения и использования баз опубликованы их владельцами. REVEL предназначен для миссенс-SNV. Держите доступные оценки и идентификаторы транскрипта вместе.

MANE Select/Plus Clinical и частоты gnomAD доступны через параметры VEP и содержимое кэша. Для точных AC/AN по популяциям или другого релиза gnomAD подключите соответствующий аллельный VCF самостоятельно. BEDTools использует треки GRCh38, которые вы укажете при вызове.

## Зафиксировать версии

Сохраните вывод `bcftools --version`, `bedtools --version`, `vep --help` и номер релиза AnnotSV. Для FASTA, GTF/GFF3, каждого трека и базы укажите сборку, релиз/дату, источник и контрольную сумму. Сохраните параметры запуска и набор образцов рядом с результатами. [Опции VEP](https://www.ensembl.org/info/docs/tools/vep/script/vep_options.html)
