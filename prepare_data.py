"""
prepare_data.py - Team Peacock, CSCI 325 Final Project (CIC-IDS2017)

Shared data preparation, so the whole team trains and tests on exactly the same data.

HOW TO USE
1. Put this file in the same folder as the MachineLearningCVE folder, or alongside the 8 CSV files.
2. Install the libraries once:   pip3 install pandas numpy scikit-learn pyarrow
3. Run it once:                  python3 prepare_data.py
   This creates data_splits/full/ and data_splits/sample/, each with train, val and test.
   It should finish with train 1,745,540 / val 374,044 / test 374,045 rows (full),
   and 174,574 / 37,413 / 37,412 rows (sample). If your numbers differ, let me know!
4. In your own code:
       from prepare_data import load_splits
       data = load_splits("sample")     # ~10% of each split, for quick experiments
       data = load_splits("full")       # everything, for final results
       data["X_train"], data["y_train"], data["X_val"], data["y_val"], data["X_test"], data["y_test"]
       data["labels_test"]              # attack type of each test flow (for analysis only)
       data["feature_names"]            # names of the 69 input columns
       load_splits("sample", drop_features=["Destination Port"])   # train without a feature

WHAT IT DOES
- Combines the 8 CSV files (2,830,743 flows, 78 measurements + Label).
- Cleans: fixes column names and label text; drops the duplicated column and the 8 constant
  columns (69 features left); drops rows with infinity or missing values, rows with impossible
  negative values, exact duplicate rows, and rows whose measurements appear with different labels.
  Result: 2,493,629 flows.
- Target: is_attack (0 = benign, 1 = attack). Label (the attack type) is kept for analysis only.
- Splits 70 / 15 / 15, stratified by attack type, seed 42.
- Sample: 10% of each attack type in each split (at least 10 rows, or all of them if fewer).
- Saves UNSCALED parquet files. load_splits() scales them (signed log + standardise),
  learning the scaling from the training set only.
"""
import glob
import os
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

SEED = 42
SAMPLE_FRAC = 0.10
MIN_PER_LABEL = 10

# Folders are found relative to THIS FILE, so the code works no matter where it is run from
HERE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(HERE, "MachineLearningCVE")
SPLITS_DIR = os.path.join(HERE, "data_splits")


# Part 1: load
def load_raw():
    paths = sorted(glob.glob(os.path.join(RAW_DIR, "*.csv"))) # sorted so that the file paths are similar on all laptops
    if not paths and RAW_DIR != HERE:
        paths = sorted(glob.glob(os.path.join(HERE, "*.csv")))
    if not paths:
        raise FileNotFoundError(
            f"No CSV files found in {RAW_DIR!r} or {HERE!r}. "
            "Place the dataset CSV files in one of these folders."
        )

    frames = []
    for path in paths:
        df = pd.read_csv(path, encoding="latin1")
        df.columns = df.columns.str.strip()
        numeric = df.columns.drop("Label")
        # Store the 78 measurement columns as float32 instead of the default float64:
        # half the memory (~0.9 GB instead of ~1.8 GB), it's the number type PyTorch uses,
        # and everyone gets identical duplicate-removal results.
        df[numeric] = df[numeric].astype("float32")
        frames.append(df)
        print(f"  {os.path.basename(path):60s} {len(df):>9,} rows")

    data = pd.concat(frames, ignore_index=True) # ignore_index=True so that the new dataframe gets continuous numbering instead of keeping their old numbers
    return data


# Part 2: clean
def clean(data):
    data["Label"] = data["Label"].str.replace("ï¿½", "-", regex=False).str.strip()

    data = data.drop(columns=["Fwd Header Length.1"]) # dataset's problem as it had two Fwd Header Length headers

    features = [c for c in data.columns if c != "Label"] # make sure Labels is not one of the columns that's getting dropped
    constant = [c for c in features if data[c].nunique() <= 1] # check if any columns have constant values and drop them as these won't help the model in any way
    data = data.drop(columns=constant)
    features = [c for c in data.columns if c != "Label"]
    print(f"  dropped 1 duplicate column and {len(constant)} constant columns -> {len(features)} features")

    cleaning_log = [] # a log for all cleaning done during this stage

    before = len(data)
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    cleaning_log.append(("infinities or missing values", before - len(data), len(data)))

    allowed_negative = ["Init_Win_bytes_forward", "Init_Win_bytes_backward"]
    check = [c for c in features if c not in allowed_negative]
    ok = (data[check] >= 0).all(axis=1)
    
    before = len(data)
    data = data[ok]
    cleaning_log.append(("impossible negative values", before - len(data), len(data)))

    before = len(data)
    data = data.drop_duplicates()
    cleaning_log.append(("exact duplicate rows", before - len(data), len(data)))

    conflict = data.duplicated(subset=features, keep=False)
    before = len(data)
    data = data[~conflict]
    cleaning_log.append(("conflicting labels", before - len(data), len(data)))

    data = data.reset_index(drop=True)
    data["is_attack"] = (data["Label"] != "BENIGN").astype("int64")
    return data, cleaning_log


# Part 3: split
def split(data):
    train, tmp = train_test_split(data, test_size=0.30, stratify=data["Label"], random_state=SEED) # random_state = SEED so that the shuffle while splitting the model is identical on every laptop
    val, test = train_test_split(tmp, test_size=0.50, stratify=tmp["Label"], random_state=SEED)
    return {"train": train, "val": val, "test": test}


# Part 4: sample and save
def stratified_sample(split_df):
    parts = []
    for label, group in split_df.groupby("Label"):
        n = max(round(len(group) * SAMPLE_FRAC), min(len(group), MIN_PER_LABEL))
        parts.append(group.sample(n=n, random_state=SEED))
    return pd.concat(parts).sample(frac=1, random_state=SEED)


def save(splits, folder):
    os.makedirs(folder, exist_ok=True)
    for name, part in splits.items():
        path = os.path.join(folder, f"{name}.parquet")
        part.reset_index(drop=True).to_parquet(path, index=False)


# Part 5: load_splits (used by everyone)
def signed_log(a):
    return np.sign(a) * np.log1p(np.abs(a))


def load_splits(size="sample", drop_features=None, scale=True):
    folder = os.path.join(SPLITS_DIR, size)

    # Read the three saved tables into dictionaries
    tables = {}
    for name in ["train", "val", "test"]:
        tables[name] = pd.read_parquet(os.path.join(folder, f"{name}.parquet"))

    # Decide which columns are inputs: everything except the answers ("Label", "is_attack")
    features = [c for c in tables["train"].columns if c not in ("Label", "is_attack")]
    if drop_features:
        features = [c for c in features if c not in drop_features]

    # Turn each table into X (inputs), y (0/1 answers) and labels (attack types)
    X, y, labels = {}, {}, {}
    for name, table in tables.items():
        X[name] = table[features].to_numpy(dtype="float32", copy=True)
        y[name] = table["is_attack"].to_numpy(dtype="int64", copy=True)
        labels[name] = table["Label"].to_numpy()

    # Scale: LEARN from train only, then APPLY to all three
    scaler = None
    if scale:
        scaler = StandardScaler().fit(signed_log(X["train"]))
        for name in X:
            X[name] = scaler.transform(signed_log(X[name])).astype("float32")

    # Hand everything back in one dictionary
    data = {"feature_names": features, "scaler": scaler}
    for name in ["train", "val", "test"]:
        data[f"X_{name}"] = X[name]
        data[f"y_{name}"] = y[name]
        data[f"labels_{name}"] = labels[name]
    return data


# summary printout
def print_counts(splits, title):
    print(f"\n{title}")
    counts = {}
    for name, part in splits.items():
        counts[name] = part["Label"].value_counts()
    print(pd.DataFrame(counts).to_string())
    for name, part in splits.items():
        print(f"  {name:5s}: {len(part):>9,} rows, attack share {part['is_attack'].mean():.4%}")


# run everything (only when started directly)
if __name__ == "__main__":
    start = time.time()

    print("Part 1: loading the 8 CSV files")
    data = load_raw()
    print(f"  total: {len(data):,} rows")

    print("Part 2: cleaning")
    data, cleaning_log = clean(data)
    print(pd.DataFrame(cleaning_log, columns=["step", "rows removed", "rows left"]).to_string(index=False))

    print("Part 3: splitting 70 / 15 / 15")
    full = split(data)

    print("Part 4: sampling and saving")
    sample = {}
    for name, part in full.items():
        sample[name] = stratified_sample(part)
    save(full, os.path.join(SPLITS_DIR, "full"))
    save(sample, os.path.join(SPLITS_DIR, "sample"))

    print_counts(full, "FULL splits: rows per attack type")
    print_counts(sample, "SAMPLE splits: rows per attack type")
    print(f"\nDone in {time.time() - start:.0f} s. Files are in {SPLITS_DIR}")
