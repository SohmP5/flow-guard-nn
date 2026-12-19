# Flow Guard

**Network traffic analysis and machine learning research using the CICIDS2017 intrusion detection dataset.**

Flow Guard is a Python-based project for exploring labeled network-flow data, preparing datasets, and experimenting with network intrusion detection workflows. The repository focuses on reproducible analysis code and notebooks rather than storing large raw or generated datasets in Git.

> **Project scope:** This README describes the project structure and data-handling setup currently known. Specific models, preprocessing decisions, and evaluation results should be documented after they are verified in the notebook and scripts.

## Project objectives

- Explore labeled network traffic associated with benign activity and attack scenarios.
- Prepare local data for machine learning experiments.
- Document analytical and evaluation workflows in a Jupyter notebook.
- Keep source code version-controlled while managing large data files outside Git.

## Dataset

The project uses **CICIDS2017**, published by the Canadian Institute for Cybersecurity at the University of New Brunswick. The dataset provides labeled network-flow CSV files derived from network traffic and includes benign traffic and several attack scenarios.

**Official dataset page:** https://www.unb.ca/cic/datasets/ids-2017.html

### Local data files

The working dataset includes day-based files such as:

- `Monday-WorkingHours.pcap_ISCX.csv`
- `Tuesday-WorkingHours.pcap_ISCX.csv`
- `Wednesday-workingHours.pcap_ISCX.csv`
- `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`
- `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`
- `Friday-WorkingHours-Morning.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`

These files are **not included in this repository**. Obtain the data from the official provider and retain the filenames expected by the local preparation script and notebook. The directory paths used by the code should be checked before running it.

## Repository structure

```text
flow-guard/
├── .gitignore
├── README.md
├── prepare_data.py         # Data preparation script
└── flow_guard_final.ipynb  # Analysis / experimentation notebook
```

Additional files held **locally but ignored by Git** may include:

```text
data_splits/
├── full/
│   ├── train.parquet
│   ├── val.parquet
│   └── test.parquet
└── sample/
    ├── train.parquet
    ├── val.parquet
    └── test.parquet
```

The existence of the train, validation, and test files reflects the local project layout; it does not, by itself, establish the splitting strategy or rule out data leakage. See the code for the actual preparation and evaluation logic.

## Getting started

1. **Clone the repository** and open it in your Python development environment.
2. **Create a Python environment** appropriate for your operating system and tools.
3. **Review** `prepare_data.py` and the notebook imports to identify required dependencies and input paths. A pinned dependency file has not yet been documented for this project.
4. **Download CICIDS2017** from the [official dataset page](https://www.unb.ca/cic/datasets/ids-2017.html), extract the required CSVs, and place them where the code expects them.
5. **Prepare the data** using the procedure implemented in `prepare_data.py`. Confirm its expected arguments and entry point before running it.
6. **Open** `flow_guard_final.ipynb` in Jupyter or a notebook-capable editor, check its paths, and run the cells in order.

> **Reproducibility note:** Exact operating-system instructions, package versions, invocation commands, random seeds, and data-splitting rules have not been verified from the source files. Add them here once confirmed.

## Data management

Raw CICIDS2017 CSV files, generated Parquet splits, and Python caches remain on the development machine rather than in the GitHub repository.

The `.gitignore` is configured to exclude patterns similar to:

```gitignore
*.pcap_ISCX.csv
data_splits/
__pycache__/
*.pyc
.ipynb_checkpoints/
.venv/
venv/
```

This keeps version control focused on source files and documentation. The ignored datasets must be acquired or recreated separately by each contributor. Do not commit private credentials, sensitive captures, or other data without appropriate authorization.

## Workflow

1. Obtain the source traffic-flow CSVs.
2. Examine and prepare the data using `prepare_data.py`.
3. Store generated artifacts locally, where needed, under `data_splits/`.
4. Perform and document experiments in `flow_guard_final.ipynb`.
5. Record the evaluation setup and results transparently before making performance claims.

The exact transformations, features, algorithms, and metrics should be taken from the source code rather than inferred from the filenames.

## Evaluation and results

**To document after validation:**

- Task definition and target labels (for example, binary versus multiclass classification)
- Preprocessing and feature-selection steps
- Train/validation/test split methodology, including safeguards against leakage
- Models and hyperparameters evaluated
- Metrics and test-set results
- Limitations and opportunities for improvement

No accuracy, precision, recall, F1, or other benchmark score is claimed in this README without verified experimental output.

## Limitations

- This repository does not include the data needed to reproduce experiments immediately after cloning.
- Dataset preprocessing and model evaluation must be checked for train/test leakage and other sources of bias.
- A model evaluated on CICIDS2017 should not be assumed to generalize to live networks without further validation.
- This project is for research and experimentation, not a claim of production-grade intrusion prevention capability.

## Dataset attribution

CICIDS2017 is provided by the **Canadian Institute for Cybersecurity, University of New Brunswick**. Please follow the provider's usage and citation guidance:

- [CICIDS2017 official dataset page](https://www.unb.ca/cic/datasets/ids-2017.html)
- Sharafaldin, I., Lashkari, A. H., and Ghorbani, A. A. (2018). *Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization*. 4th International Conference on Information Systems Security and Privacy (ICISSP).

## Project license

A license for the Flow Guard **source code** has not been specified here. Add a `LICENSE` file if you intend to clarify permissions for others to reuse or modify the code. The dataset has separate terms from the project source code.
