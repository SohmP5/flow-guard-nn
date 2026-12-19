# Flow Guard

**Team Peacock — CSCI 325 Final Project**

Binary network intrusion detection on the **CIC-IDS2017** dataset using a PyTorch multilayer perceptron (`FlowMLP`) benchmarked against majority-class and logistic-regression baselines.

This repository contains the shared data preparation pipeline (`prepare_data.py`), exploratory experiments (`flow_guard_experiments.ipynb`), and the final reproducible evaluation notebook (`flow_guard_final.ipynb`). Large raw CSV files and generated Parquet splits are kept outside Git.

## Task definition

**Question:** Can the measurements of a single network flow distinguish benign traffic from attack traffic?

- **Task type:** Binary classification.
- **Inputs:** 69 numeric flow-level features (packet counts and sizes, inter-arrival times, TCP flags, flow rates, and destination port) produced by `prepare_data.py`.
- **Target:** `is_attack` (`0` = benign, `1` = attack). The original attack-type column (`Label`) is never used as a model input; it is retained strictly for error analysis and training-time rare-attack oversampling.
- **Ground truth:** CIC-IDS2017 was captured in a lab testbed where scripted attacks were executed from known attacker machines on recorded schedules. This provides a practical supervision signal, though later audits (Engelen et al., 2021; Lanvin et al., 2022) documented capture and labeling issues, and our own cleaning removed 1,436 flows with identical features but conflicting labels.

## Dataset and preprocessing

The project uses **CIC-IDS2017**, published by the Canadian Institute for Cybersecurity at the University of New Brunswick.

**Official dataset page:** https://www.unb.ca/cic/datasets/ids-2017.html

### Expected raw CSV files (not tracked in Git)

Place the 8 CIC-IDS2017 CSV files in a `MachineLearningCVE/` subfolder (or alongside `prepare_data.py`):

- `Monday-WorkingHours.pcap_ISCX.csv`
- `Tuesday-WorkingHours.pcap_ISCX.csv`
- `Wednesday-workingHours.pcap_ISCX.csv`
- `Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv`
- `Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv`
- `Friday-WorkingHours-Morning.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv`
- `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`

### Cleaning, splitting, and scaling (`prepare_data.py`)

- **Cleaning:** Combines all 8 CSVs (`2,830,743` raw flows, 78 measurements + `Label`), fixes column/label formatting, drops 1 duplicated column (`Fwd Header Length.1`) and 8 constant columns (`69` features remain), and removes rows with `inf`/`NaN`, impossible negative values, exact duplicates, and conflicting labels (`1,436` rows) — leaving **`2,493,629` clean flows**.
- **Stratified 70 / 15 / 15 split:** Stratified by the original multi-class `Label` with `SEED = 42` so every attack family appears proportionally in each split (~`17.05%` attack share across all splits).
- **Two dataset sizes:**
  - `full`: `1,745,540` train / `374,044` val / `374,045` test — used once for final training and evaluation.
  - `sample` (10% stratified slice per split, minimum 10 rows per attack type or all available if fewer): `174,574` train / `37,413` val / `37,412` test — used for all 3-seed architecture, hyperparameter, imbalance, and ablation experiments.
- **Leakage-free scaling:** Parquet splits are saved unscaled. `load_splits()` applies a signed log transform (`sign(x) * log1p(|x|)`) followed by `StandardScaler` fitted **strictly on the training split** and then applied to validation and test.

## Repository structure

```text
flow-guard/
├── .gitignore
├── README.md
├── prepare_data.py               # Shared cleaning, splitting, and scaling pipeline
├── flow_guard_experiments.ipynb  # Exploratory development notebook
└── flow_guard_final.ipynb        # Final 3-seed evaluation and full-data notebook

