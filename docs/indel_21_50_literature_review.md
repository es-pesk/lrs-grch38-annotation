# Функциональная аннотация LRS InDel 21–50 bp: обзор литературы

Дата составления: 11 декабря 2026 г. Референс проекта: GRCh38.

См. [каталог инструментов](indel_21_50_tools.md), [общие ресурсы](resources.md), [правила интервалов](intervals.md).

## 1. Область и критерии

Объект — герминальные инсерции и делеции человека, выявленные long-read sequencing (LRS), длиной 21–50 bp включительно. Для чистых sequence-resolved INS/DEL длина равна абсолютной разности длин REF и ALT. DELINS, BND и символические аллели требуют отдельного учёта. Ровно 50 bp выделяем в отчёте: граница small variant/SV неодинакова в публикациях. Это не меняет маршрутизацию исходных файлов текущего репозитория.

Четыре уровня анализа:

1. Геномный контекст: CDS, экзон, интрон, UTR, промотор, энхансер, повторы.
2. Молекулярные последствия: frameshift, in-frame, splice, потенциальный LoF.
3. Вычислительная приоритизация: CADD, SpliceAI, специализированные модели InDel.
4. Функциональные данные: RNA-seq, eQTL, эпигенетика и эксперименты.

Обнаружение не равно функциональной аннотации; overlap и in silico score не доказывают патогенность.

**Статус:** рабочий целевой обзор по предшествующему поиску, не PRISMA. Q1 — ориентир по SCImago/SJR в профильных категориях; год и категория квартиля каждой статьи требуют документированной проверки перед публикацией, отдельно от JCR. Не все параметры Methods и численные результаты повторно проверены при переносе в репозиторий; сверять оригиналы и supplement. Данных собственного проекта здесь нет.

## 2. Основные оригинальные исследования

### Reis et al., Nature (2023)
[The landscape of genomic structural variation in Indigenous Australians](https://doi.org/10.1038/s41586-023-06842-7) · [Figure 5](https://www.nature.com/articles/s41586-023-06842-7/figures/5).

Наиболее близкий популяционный LRS-референс: отдельно каталогизированы 136 797 large indels 20–49 bp в исследовании 141 генома. ONT; в исходном обзоре отмечены T2T-CHM13, minimap2, cuteSV с минимумом 20 bp, Jasmine, RepeatMasker и Tandem Repeat Finder (сверить параметры в Methods). Функциональный анализ включает CDS, non-CDS, межгенные области, повторы и генную constraint (LOEUF).

Для проекта: раздельная статистика INS/DEL, геномный контекст и классы повторов, сравнение с генной constraint. Координаты T2T нельзя непосредственно пересекать с GRCh38. Работа не является сравнительным benchmark VEP/SpliceAI/CADD или ACMG для 20–49 bp.

### Zhuo et al., Genome Research (2021)
[Epigenomic differences in the human and chimpanzee genomes are associated with structural variation](https://doi.org/10.1101/gr.263491.120) · [полный текст](https://pmc.ncbi.nlm.nih.gov/articles/PMC7849402/).

Диапазон 20–50 bp. Сравнительная геномика и эпигенетика: промоторы, CpG islands, энхансеры, расстояние до TSS, phastCons, GENCODE. В исходном обзоре отмечено обогащение промоторов с CpG islands (2,60× против 1,06× без CpG; сверить точные определения и знаменатели). Закономерность дополнительно исследовалась на человеческих популяционных вариантах.

Для проекта: проверить обогащение регуляторных областей, используя сопоставимый callable background и учитывая повторы, GC, тип и длину варианта. Это не клиническая аннотация популяционной LRS-выборки человека.

### Jensen et al., Genome Research (2025)
[Integration of transcriptomics and long-read genomics prioritizes structural variants in rare disease](https://doi.org/10.1101/gr.279323.124) · [рецензированный полный текст](https://pmc.ncbi.nlm.nih.gov/articles/PMC12047269/).

68 пациентов UDN, 571 контрольный LRS-геном. ONT, консенсус Sniffles2, cuteSV, SVIM и Jasmine. В обзоре отмечены 77 596 InDel 30–50 bp, 2,1× по сравнению с SRS. Watershed-SV объединяет геномную разметку и отклонения экспрессии по RNA-seq. Отдельный подсчёт 30–50 bp не подтверждает отдельную валидацию Watershed-SV на этом диапазоне; функциональный анализ преимущественно SV/TRE.

Для проекта: обоснование LRS, частот из сопоставимой технологии и интеграции RNA-seq.

### Kosugi & Terao, Genome Biology (2025)
[TRsv: simultaneous detection of tandem repeat variations, structural variations, and short indels using long read sequencing data](https://doi.org/10.1186/s13059-025-03718-z) · [полный текст](https://pmc.ncbi.nlm.nih.gov/articles/PMC12366377/).

TRsv объединяет обнаружение InDel, SV и изменений числа повторов. В обзоре отмечены 160 LRS-наборов, включая 138 HiFi геномов, анализ мотивов и повторных единиц, а также eQTL с RNA-seq (59 соответствующих образцов). Функциональные результаты не изолированы для 21–50 bp. Для проекта — классификация молекулярной природы InDel, STR/VNTR; TRsv требует исходных чтений, не универсальный аннотатор готового VCF.

### Huddleston et al., Genome Research (2017)
[Discovery and genotyping of structural variation from long-read haploid genome sequence data](https://doi.org/10.1101/gr.214007.116).

PacBio, два гаплоидных генома, варианты от 2 bp до 28 kb; каталогизация и сравнение с известными вариантами, включая близкий диапазон 20–48 bp. Для проекта — обоснование обнаружения крупных InDel и анализа новизны. Не основной источник по предсказанию молекулярных последствий.

### Дополнительные LRS-работы из исходного обзора

- Chaisson et al., Nature Communications (2019): [Multi-platform discovery of haplotype-resolved structural variation in human genomes](https://doi.org/10.1038/s41467-018-08148-z). Каталогизация и фазирование InDel <50 bp, без специального benchmark функциональной аннотации 21–50 bp.
- Garcia et al., Nature Communications (2026): [Long-read sequencing of families reveals increased germline and postzygotic mutation rates in repetitive DNA](https://doi.org/10.1038/s41467-026-70342-1). De novo варианты, повторы, функциональная разметка; проверить статус и детали статьи перед цитированием. Не отдельная оценка 21–50 bp.

## 3. Методологические работы по функциональным последствиям

| Публикация | Журнал (ориентир Q1) | Применение | Ограничение для 21–50 bp |
|---|---|---|---|
| McLaren et al. (2016), [The Ensembl Variant Effect Predictor](https://doi.org/10.1186/s13059-016-0974-4) | Genome Biology | VEP: SO consequences, HGVS, транскрипты | Нет отдельного benchmark точности для 21–50 bp; нужны корректные REF/ALT |
| [CADD v1.7 (2024)](https://doi.org/10.1093/nar/gkad989) | Nucleic Acids Research | Интегральная оценка deleteriousness | 21–49 bp — в заявленной области малых InDel; 50 bp анализировать отдельно как границу обучающего диапазона. Проверить документацию релиза |
| [TIVAN-indel (2023)](https://doi.org/10.1093/bioinformatics/btad060) | Bioinformatics | Некодирующие регуляторные InDel, GTEx и тканеспецифичная экспрессия | Техническая поддержка и представленность 21–50 bp в train/test требуют проверки |
| [MutPred-Indel (2019)](https://doi.org/10.1371/journal.pcbi.1007112) | PLOS Computational Biology | In-frame InDel, предполагаемые белковые механизмы | Отдельные анализы ограничены короткими белковыми изменениями; нельзя переносить точность на 7–16 aa |
| [SHINE (2023)](https://doi.org/10.1093/bib/bbac584) | Briefings in Bioinformatics | Белковые языковые модели, in-frame InDel | Основной benchmark ограничен до 3 aa; не валидирован для 21–50 bp |
| Jaganathan et al. (2019), [Predicting Splicing from Primary Sequence with Deep Learning](https://doi.org/10.1016/j.cell.2018.12.015) | Cell | SpliceAI | Предрассчитанные InDel ограничены по длине; для крупных простых INS/DEL нужен отдельный запуск и проверка валидности |
| [REVEL (2016)](https://doi.org/10.1016/j.ajhg.2016.08.016) | American Journal of Human Genetics | Миссенс-SNV | Не применять к InDel |

Для чистого InDel внутри CDS и без изменения сплайсинга длины 21, 24, 27, 30, 33, 36, 39, 42, 45, 48 bp соответствуют 7–16 aa. Остальные длины дают сдвиг рамки; это свойство возможных длин, а не наблюдаемое распределение. Реальное последствие зависит от транскрипта и контекста.

## 4. Дополнительная литература вне строгого основного списка

- Santos et al. (2025), International Journal of Molecular Sciences: [Investigating the Performance of Oxford Nanopore Long-Read Sequencing with Respect to Illumina Microarrays and Short-Read Sequencing](https://doi.org/10.3390/ijms26104492). Точное окно 21–50 bp, категории 1–5, 6–20, 21–50 bp. Benchmark коллинга, а не функциональной аннотации; SRS как эталон может недоучитывать истинные LRS-варианты. Квартиль проверить по году и категории. В исходном обзоре приведены precision 62,4%/25,0% и sensitivity 88,4%/57,2% для high/low complexity regions — сверить оригинальные определения.
- Ji et al. (2024), Molecular Genetics and Genomics: [Unveiling novel genetic variants in 370 challenging medically relevant genes using the long read sequencing data of 41 samples from 19 global populations](https://doi.org/10.1007/s00438-024-02158-x). Отмечена 41 bp инсерция CHMP1A с frameshift-аннотацией VEP (Fig. 4F); проверить оригинальную фигуру. Не включать в строгий Q1-список без подтверждения квартиля.
- Abderrazzaq et al. (2026): [Calibration of in-frame indel variant effect predictors for clinical variant classification](https://doi.org/10.64898/2026.04.15.718599). В исходном обзоре — препринт ClinGen, InDel до 50 bp, калибровка моделей. Проверить статус рецензирования; не считать Q1 без подтверждения публикации.

## 5. Сводка и приоритет чтения

| Работа | Размер | LRS | Что переносим в проект |
|---|---|---|---|
| Reis 2023 | 20–49 | Да | Геномные области, повторы, constraint |
| Zhuo 2021 | 20–50 | Сравнительная геномика | Регуляторное обогащение, CpG, TSS |
| Jensen 2025 | 30–50 | Да | Коллинг, частоты, концепция RNA-seq для SV |
| Kosugi 2025 | Разные | Да | STR/VNTR, мотивы, eQTL |
| Huddleston 2017 | 2 bp–28 kb | Да | Обнаружение, новизна |
| VEP 2016 | InDel | Не требуется | Транскриптные последствия |
| CADD 2024 | Малые InDel | Не требуется | Приоритизация, контроль 50 bp |
| TIVAN-indel 2023 | Малые InDel | Не требуется | Некодирующие эффекты (проверить) |
| MutPred-Indel 2019 | In-frame | Не требуется | Белковые эффекты (проверить) |
| SHINE 2023 | До 9 bp в основном benchmark | Не требуется | Отрицательный пример ограничения |

Читать сначала Reis и Zhuo, затем Jensen, TRsv, VEP и CADD. Проверять квартиль на [SCImago](https://www.scimagojr.com/) и сохранять год, категорию и источник.

## 6. Предложение для GRCh38-пайплайна

1. QC и sequence-resolved VCF: сохранить ID, REF/ALT, GT, DP, поддержку чтениями; контролировать референс и представление повторных аллелей. Исходная нормализация и правила проекта описаны отдельно.
2. VEP + MANE/GENCODE для молекулярных последствий; bcftools csq для фазированных вариантов; не заменять аллельную аннотацию интервальной.
3. BEDTools + GENCODE, ENCODE SCREEN, CpG islands, TSS, RepeatMasker, TRF, GIAB stratifications. AnnotSV — дополнительный структурный контекст при подходящем входе; не считать малую делецию автоматически CNV.
4. Coding: LOFTEE, AutoPVS1, InterPro/Pfam; in-frame модели только после проверки поддержки.
5. Splice: VEP splice terms, отдельный SpliceAI de novo и, при наличии, RNA-seq.
6. Regulatory: тканеспецифичные cCRE, conservation (phyloP, phastCons, GERP), GTEx, экспериментальные TIVAN-indel scores.
7. CADD для поддерживаемых InDel, отдельно учитывать 50 bp; частоты ClinVar/gnomAD и сопоставимые LRS-каталоги; GenCC/G2P/ClinGen для генного контекста.

Рекомендуемые поля: CHROM, POS, REF, ALT, SVLEN, SVTYPE, source_id, GT, DP, supporting_reads, Gene, Transcript, Consequence, Impact, HGVSc, HGVSp, domain, splice_score/status, distance_to_TSS, cCRE, CpG, repeat_class/family/motif, conservation, AF/AC/AN, LOEUF, ClinVar significance/review, prediction score/status, версия базы и сборка.

## 7. План исследования и research gap

- Функциональный ландшафт: INS/DEL раздельно, повторные/неповторные регионы, coding/non-coding; проверить обогащение промоторов с CpG относительно callable background, а не всей длины генома без поправок.
- Аннотируемость по длине: 1–10, 11–20, 21–30, 31–40, 41–49, ровно 50, 51–100 bp. Для каждого инструмента фиксировать все входные аллели, eligible, scored, missing, unsupported и ошибки; доля scored не равна точности. Использовать корректные знаменатели.
- Benchmark предикторов: независимые патогенные/доброкачественные аллели, разбивка по механизму, длине, INS/DEL, повторам; проверка утечки обучающих данных. AUROC, AUPRC, MCC, чувствительность, специфичность, калибровка и coverage. Отсутствие ClinVar не равно benign.
- Отсутствие частоты в short-read базе может отражать неполную обнаруживаемость. Не считать автоматическим PM2 или доказательством новизны.

В рассмотренной подборке не выявлено исследования, одновременно ограниченного человеческими LRS InDel 21–50 bp, охватывающего coding и non-coding, повторы, сравнение нескольких функциональных моделей и независимую валидацию. Это **гипотеза research gap**, а не доказанная уникальность; для статьи необходим воспроизводимый поиск PubMed, Scopus/Web of Science с датой, строками поиска, критериями исключения и проверкой квартилей.

> Long-read sequencing improves detection of intermediate-sized insertions and deletions. However, the extent to which existing functional annotation and variant effect prediction methods adequately characterize indels spanning 21–50 bp remains an open question. A size-stratified assessment of annotation coverage and prediction performance is warranted.

Предлагаемое название: *Functional and clinical annotation of intermediate-sized insertion–deletion variants (21–50 bp) identified by long-read genome sequencing*.
