# RCV1 Dataset - Reformatted

A reformatted version of the **Reuters Corpus Volume I (RCV1)** dataset for Hierarchical Multi-Label Text Classification (HMTC) research.

> ⚠️ **Important**: This repository does not create a new dataset. It simply reformats the classic RCV1 dataset to make it more accessible for modern research workflows. All credit belongs to the original authors. Please follow the original licensing terms and cite the original paper when using this dataset.

---

## About RCV1

The Reuters Corpus Volume I (RCV1) is one of the most well-known and high-quality benchmark datasets for text classification, particularly for **Hierarchical Multi-Label Text Classification (HMTC)**. It has been widely used in the research community for over two decades.

### Why This Reformatted Version?

The original RCV1 dataset:
- Contains a large number of XML files organized by date folders
- Has a complex code structure that requires significant preprocessing
- Is not directly usable in modern machine learning pipelines

This reformatted version aims to:
- Provide clean, easy-to-use CSV files
- Convert cryptic codes to human-readable label descriptions
- Include hierarchical label paths for HMTC research
- Apply the RCV1-v2 corrections as specified in the original paper

---

## Original Resources & Citation

### Original Paper (Required Citation)

When using this dataset, you **must** cite the original paper:

> Lewis, D. D., Yang, Y., Rose, T. G., & Li, F. (2004). RCV1: A New Benchmark Collection for Text Categorization Research. *Journal of Machine Learning Research*, 5, 361-397.

📄 **Paper PDF**: [https://jmlr.org/papers/volume5/lewis04a/lewis04a.pdf](https://jmlr.org/papers/volume5/lewis04a/lewis04a.pdf)

### Accessing the Original Dataset

- **Scikit-learn**: Provides vectorized features only, not the original text
  - [https://scikit-learn.org/0.18/datasets/rcv1.html](https://scikit-learn.org/0.18/datasets/rcv1.html)
  
- **Original Data Application**: To access the raw text, you must apply through NIST/TREC
  - [https://trec.nist.gov/data/reuters/reuters.html](https://trec.nist.gov/data/reuters/reuters.html)
  - ⚡ **Please apply for access before using this reformatted dataset**

- **RCV1-v2 Correction Files**: Required for correcting the original RCV1 to RCV1-v2
  - [https://www.daviddlewis.com/resources/testcollections/rcv1/](https://www.daviddlewis.com/resources/testcollections/rcv1/)
  - Includes vectorized data and correction files

---

## RCV1-v2 Corrections

The original RCV1 dataset requires corrections to become RCV1-v2, as described in the original paper. **This reformatted dataset has already applied all corrections**, including:

1. **Document filtering**: Removed documents not in the valid RCV1-v2 ID list
2. **Topic corrections**: Updated topic labels using `rcv1-v2.topics.qrels`
3. **Industry corrections**: Updated industry labels using `rcv1-v2.industries.qrels`
4. **Region corrections**: Updated region labels using `rcv1-v2.regions.qrels`

All correction files and category encoding information are stored in the `rcv1_appendix/` folder. Processing scripts are available in the `tools/` folder.

---

## Dataset Statistics (LYRL2004 Split)

Following the original paper, we use the **LYRL2004 split**:

| Split | Date Range | Document IDs | Documents |
|-------|------------|--------------|-----------|
| **Training** | Aug 20, 1996 – Aug 31, 1996 | 2286 – 26150 | 23,149 |
| **Test** | Sep 1, 1996 – Aug 19, 1997 | 26151 – 810596 | 781,265 |
| **Total** | | | **804,414** |

### Label Hierarchies

| Category | Top-Level | Total Labels |
|----------|-----------|--------------|
| Topics | 4 | 103 |
| Industries | 10 | 365 |
| Regions | 366 (flat) | 366 |

---

## Repository Structure

```
RCV1-Dataset/
├── csv_files/                  # Reformatted CSV files (one per date)
│   ├── 19960820.csv
│   ├── 19960821.csv
│   └── ...
├── catagories/                 # Label hierarchy JSON files
│   ├── topics.json
│   ├── industries.json
│   └── regions.json
├── rcv1_appendix/              # Original appendix files
│   ├── v1_to_v2/               # RCV1-v2 correction files
│   ├── topics/                 # Topic hierarchy files
│   ├── industries/             # Industry hierarchy files
│   └── regions/                # Region code files
├── tools/                      # Processing scripts
│   ├── xml_to_csv.py           # Convert XML to CSV
│   ├── topics_to_json.py       # Build topic hierarchy JSON
│   ├── industries_to_json.py   # Build industry hierarchy JSON
│   └── regions_to_json.py      # Build region mapping JSON
├── lewis04a.pdf                # Original paper
└── README.md
```

---

## CSV Format

Each CSV file contains 6 columns:

| Column | Description |
|--------|-------------|
| `Number` | Document ID |
| `Topics` | Topic labels (hierarchical paths with `>`, multiple labels separated by `\|`) |
| `Regions` | Region labels (multiple labels separated by `\|`) |
| `Industries` | Industry labels (hierarchical paths with `>`, multiple labels separated by `\|`) |
| `Title` | Article headline |
| `Body` | Article text |

### Example

```csv
Number,Topics,Regions,Industries,Title,Body
2286,"MARKETS>BOND MARKETS|MARKETS>EQUITY MARKETS|ECONOMICS>ECONOMIC PERFORMANCE","MEXICO","None","Recovery excitement brings Mexican markets to life.","Emerging evidence that Mexico's economy was back..."
```

### Label Path Format

- Hierarchical paths use `>` as separator: `CORPORATE/INDUSTRIAL>PERFORMANCE>ACCOUNTS/EARNINGS`
- Multiple labels use `|` as separator: `MARKETS>BOND MARKETS|MARKETS>EQUITY MARKETS`
- Only leaf nodes are included (parent nodes are filtered out)
- Missing labels show as `None`

---

## Related Datasets

### Other HMTC Datasets

- **BlurbGenreCollection (Reformatted)**: Another classic HMTC dataset, reformatted with the same principles
  - 🔗 [https://github.com/xueyaowan/BlurbGenreCollection](https://github.com/xueyaowan/BlurbGenreCollection)

---

## 🤖 LLM-based HMTC Methods — *Work in Progress!*

Excited about hierarchical multi-label text classification? So are we! 

We're cooking up some fresh LLM-based approaches for HMTC on these two legendary datasets. Large language models meet classic benchmarks — what could go wrong? (Famous last words... 😅)

> 🔗 Link: *Coming soon — stay curious!*

---

## License & Terms of Use

This reformatted dataset is subject to the original RCV1 licensing terms from NIST/TREC. Please:

1. **Apply for access** at [https://trec.nist.gov/data/reuters/reuters.html](https://trec.nist.gov/data/reuters/reuters.html)
2. **Follow original terms** as specified by NIST/TREC
3. **Cite the original paper** in any publications

---

## Acknowledgments

We express our deep gratitude to the original authors for creating and maintaining this invaluable resource for the research community:

- David D. Lewis, Yiming Yang, Tony G. Rose, and Fan Li for the original RCV1 paper
- Reuters Ltd. for providing the original news articles
- NIST/TREC for hosting and maintaining access to the dataset

This reformatting effort is solely intended to facilitate research and make the dataset more accessible to the academic community.