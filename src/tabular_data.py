"""Shared input/split/conditioning for the independent Part A notebooks.

No estimators fit at import time. Stages 06–07 use load/split/audit only: their
predictive preprocessing is fitted separately inside each CV training fold.
"""
from pathlib import Path
import hashlib
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd
from sklearn import config_context
from sklearn.impute import KNNImputer
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ID, TARGET, ZIP = "patient_id", "DiagPeriodL90D", "patient_zip3"
CLINICAL_FIELDS = {"breast_cancer_diagnosis_code", "breast_cancer_diagnosis_desc",
    "metastatic_cancer_diagnosis_code", "metastatic_first_novel_treatment",
    "metastatic_first_novel_treatment_type"}
CATEGORICAL_FEATURES = ["patient_race", "payer_type", "patient_state", "Region", "Division"]
REPRESENTATIVE_FEATURES = ["patient_age", "bmi", "density", "income_household_median",
    "education_college_or_above", "PM25"]
MISSING_TOKEN = "__WIDS_MISSING__"
KNN_MEMORY_MIB = 128
LR_SETTINGS = dict(C=1., l1_ratio=0., solver="lbfgs", fit_intercept=True,
    max_iter=2000, tol=1e-4, class_weight=None, random_state=42)


def numerical_columns(frame):
    forbidden = CLINICAL_FIELDS | {ID, TARGET, ZIP, *CATEGORICAL_FEATURES, "patient_gender"}
    return [column for column in frame.select_dtypes("number") if column not in forbidden]


def load_data(root, expected_shape=(12906, 83), *, csv_path=None):
    """Read the training file only, preserving ZIP tokens and returning its SHA-256."""
    path = Path(csv_path) if csv_path is not None else Path(root) / "data/raw/training.csv"
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    frame = pd.read_csv(path, dtype={ZIP: "string"})
    missing_columns = {ID, TARGET, ZIP} - set(frame.columns)
    if missing_columns:
        raise ValueError(f"Missing training CSV columns: {', '.join(sorted(missing_columns))}")
    if expected_shape is not None and frame.shape != expected_shape:
        raise ValueError(f"Unexpected training shape: {frame.shape}")
    if not (frame.columns.is_unique and frame[ID].notna().all() and frame[ID].is_unique
            and frame[ZIP].notna().all() and frame[TARGET].notna().all()
            and set(frame[TARGET].unique()) == {0, 1}):
        raise ValueError("Training schema/ID/ZIP/target integrity check failed")
    return frame, checksum


def split_data(frame):
    """Reproduce the existing ZIP group reserve (42) and inner validation (43)."""
    development_pos, reserved_pos = next(GroupShuffleSplit(
        n_splits=1, test_size=.20, random_state=42).split(frame, groups=frame[ZIP]))
    development = frame.index[development_pos]
    train_pos, validation_pos = next(GroupShuffleSplit(
        n_splits=1, test_size=.25, random_state=43).split(
            development, groups=frame.loc[development, ZIP]))
    train, validation, reserved = development[train_pos], development[validation_pos], frame.index[reserved_pos]
    for left, right in [(train, validation), (train, reserved), (validation, reserved)]:
        assert left.intersection(right).empty
        assert set(frame.loc[left, ZIP]).isdisjoint(frame.loc[right, ZIP])
    assert len(train) + len(validation) + len(reserved) == len(frame)
    return train, validation, reserved


def grouped_cv_folds(frame, train_index, *, seed=42):
    """Return the common five positional folds for selection and resampling."""
    train = frame.loc[train_index, [TARGET, ZIP]]
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    return list(splitter.split(np.zeros(len(train)), train[TARGET], groups=train[ZIP]))


def prepare_numeric_training(frame, train_index, columns):
    """Original train-only kNN10 preparation for descriptive Stages 03–05.

    Return observed input, its missing mask, fitted observed-value scaler/imputer,
    standardized incomplete input, and completed frames in raw/standardized units.
    Restore every originally observed cell exactly after inverse transformation.
    """
    original = frame.loc[train_index, columns].copy(deep=True)
    missing = original.isna()
    scaler = StandardScaler().fit(original)
    standardized = scaler.transform(original)
    imputer = KNNImputer(n_neighbors=10, weights="uniform", metric="nan_euclidean",
                         keep_empty_features=True).fit(standardized.copy())
    with threadpool_limits(limits=1), config_context(working_memory=KNN_MEMORY_MIB):
        estimates = pd.DataFrame(scaler.inverse_transform(imputer.transform(standardized.copy())),
                                 index=train_index, columns=columns)
    completed = original.where(~missing, estimates)
    completed_z = pd.DataFrame(scaler.transform(completed), index=train_index, columns=columns)
    assert np.isfinite(completed.to_numpy()).all()
    pd.testing.assert_frame_equal(completed.where(~missing), original)
    return original, missing, scaler, imputer, standardized, completed, completed_z


def memory_gib():
    """Report physical and available memory for the distance-based experiments."""
    total = available = np.nan
    if sys.platform == "darwin":
        total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True))/1024**3
        vm = subprocess.check_output(["vm_stat"], text=True)
        page_size = int(re.search(r"page size of (\d+) bytes", vm).group(1))
        available = sum(int(re.search(rf"Pages {name}:\s+(\d+)", vm).group(1))
                        for name in ["free", "inactive", "speculative"])*page_size/1024**3
    elif hasattr(os, "sysconf"):
        total = os.sysconf("SC_PHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")/1024**3
        available = os.sysconf("SC_AVPHYS_PAGES")*os.sysconf("SC_PAGE_SIZE")/1024**3
    return total, available


def numeric_audit(df, train_index, validation_index):
    """Existing 69-feature eligibility rules and source/timing notes, without fitting."""
    numerical_candidates = numerical_columns(df)
    forbidden = CLINICAL_FIELDS | {ID, TARGET, ZIP, *CATEGORICAL_FEATURES, "patient_gender"}
    expanded_train_all = df.loc[train_index, numerical_candidates].copy(deep=True)
    expanded_reference_all = df.loc[validation_index, numerical_candidates].copy(deep=True)
    assert set(numerical_candidates).isdisjoint(forbidden)

    # Dictionary-confirmed population/household shares; rent_burden is a ratio, not a <=100 share.
    other_context = {"population", "density", "age_median", "family_size",
                     "income_household_median", "income_individual_median", "housing_units",
                     "home_value", "rent_median", "commute_time", "rent_burden", "poverty"}
    air_features = {"Ozone", "PM25", "N02"}
    bounded_share_features = set(numerical_candidates) - other_context - air_features - {"patient_age", "bmi"}
    eligibility_rows = []
    for column in numerical_candidates:
        train_column = expanded_train_all[column]
        observed_values = df[column].dropna().to_numpy()
        support = (train_column.count() >= 2 and train_column.nunique() >= 2
                   and np.isfinite(train_column.std(ddof=0)) and train_column.std(ddof=0) > 0
                   and expanded_reference_all[column].count() >= 10
                   and np.isfinite(observed_values).all())
        if column == "patient_age":
            role, reason = "Tuổi cá nhân", "Chưa rõ mốc ghi tuổi so với mốc dự báo"
        elif column == "bmi":
            role, reason = "BMI cá nhân", "Ghi sau chẩn đoán di căn, chỉ xét hồi cứu"
        elif column == "poverty":
            role, reason = "Số liệu khu vực chưa rõ nghĩa", "Các mô tả nguồn mâu thuẫn, chưa đủ căn cứ để xem là tỷ lệ có biên"
        elif column in air_features:
            role, reason = "Chỉ số không khí theo ZIP3", "Chưa xác minh đơn vị, năm đo và thời điểm có dữ liệu"
        elif column in bounded_share_features:
            role, reason = "Tỷ lệ khu vực trong [0, 100]", "Kỳ tham chiếu chưa rõ. Giá trị MICE có thể vượt miền hợp lệ."
        else:
            role, reason = "Thống kê số theo khu vực", "Kỳ tham chiếu chưa rõ, đơn vị tùy trường"
        if column == "rent_burden":
            reason += ". Tỷ lệ tiền thuê trên thu nhập có thể vượt 100%."
        if column == "widowed":
            reason += ". Các mô tả nguồn chưa thống nhất."
        eligibility_rows.append({"Feature": column, "Semantic role": role,
            "Missing %": df[column].isna().mean()*100, "Observed N": int(df[column].count()),
            "Unique N": int(df[column].nunique()),
            "Train availability": f"{train_column.count()} quan sát, {train_column.nunique()} giá trị phân biệt",
            "Eligibility": "Đủ điều kiện hồi cứu" if support else "Thiếu quan sát, không hữu hạn hoặc độ lệch chuẩn không hợp lệ",
            "Reason": reason})
    numerical_eligibility = pd.DataFrame(eligibility_rows).set_index("Feature")
    assert len(numerical_eligibility) == 69 and numerical_eligibility.Eligibility.eq("Đủ điều kiện hồi cứu").all()
    return numerical_eligibility, bounded_share_features


def categorical_audit(df, train_index):
    """Describe the categorical roles used in encoding and feature selection."""
    numerical_candidates = numerical_columns(df)
    clinical_fields = CLINICAL_FIELDS
    encoding_audit_fields = [c for c in df if c not in numerical_candidates]
    encoding_meanings = {"patient_race": "Chủng tộc ghi trong hồ sơ", "payer_type": "Loại bên chi trả",
        "patient_state": "Bang cư trú", "patient_zip3": "Khóa nhóm địa lý ZIP3",
        "patient_gender": "Giới tính ghi trong hồ sơ", "Region": "Vùng địa lý",
        "Division": "Tiểu vùng địa lý", "breast_cancer_diagnosis_code": "Mã ICD-9/10 dạng định danh, kể cả khi chỉ gồm chữ số",
        "breast_cancer_diagnosis_desc": "Văn bản mô tả mã chẩn đoán",
        "metastatic_cancer_diagnosis_code": "Mã ICD-10 của chẩn đoán di căn",
        "metastatic_first_novel_treatment": "Điều trị mới đầu tiên sau chẩn đoán di căn",
        "metastatic_first_novel_treatment_type": "Loại điều trị mới đầu tiên sau chẩn đoán di căn",
        ID: "Mã định danh bệnh nhân", TARGET: "Nhãn kết cục nhị phân"}
    encoding_audit_rows = []
    for feature in encoding_audit_fields:
        values = df.loc[train_index, feature]
        counts = values.value_counts(dropna=True)
        rare = counts[counts/len(values) < .01]
        if feature in [ID, TARGET, ZIP]:
            eligibility, reason = "Loại khỏi đầu vào", "ID, nhãn hoặc khóa dùng để chia tập"
        elif feature in clinical_fields:
            eligibility, reason = "Loại khỏi đầu vào", "Thời điểm hoặc ý nghĩa lâm sàng chưa rõ. Điều trị diễn ra sau chẩn đoán. Mô tả thuộc dữ liệu văn bản."
        elif values.nunique() <= 1:
            eligibility, reason = "Loại khỏi đầu vào", "Các giá trị quan sát trong tập huấn luyện chỉ có một mức"
        else:
            eligibility, reason = "Đủ điều kiện hồi cứu", "Biến định danh phù hợp để so sánh cách mã hóa. Khả dụng cho dự báo sớm chưa được xác minh."
        timing = ("Ghi vào ngày chẩn đoán di căn, chưa rõ có từ trước hay không"
                  if feature in ["payer_type", "patient_state", "patient_gender", ZIP]
                  else "Sau chẩn đoán di căn" if "novel_treatment" in feature else "Chưa rõ mốc ghi nhận hoặc kỳ tham chiếu")
        encoding_audit_rows.append({"Feature": feature, "Storage dtype": str(values.dtype),
            "Semantic meaning": encoding_meanings[feature], "Observed categories": int(values.nunique()),
            "Missing N": int(values.isna().sum()), "Missing %": values.isna().mean()*100,
            "Rare observed categories <1%": len(rare), "Rows in rare categories %": rare.sum()/len(values)*100,
            "Cardinality >20": values.nunique() > 20, "Genuine ordinal meaning": "Chưa có thứ tự được xác minh" if feature != TARGET else "Chỉ dùng làm nhãn",
            "Temporal availability": timing, "Baseline predictor approved": False, "Encoding eligibility": eligibility, "Reason": reason})
    encoding_audit = pd.DataFrame(encoding_audit_rows).set_index("Feature")
    return encoding_audit
