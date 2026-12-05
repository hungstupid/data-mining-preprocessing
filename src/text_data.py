"""Read-only source, duplicate and fixed-split helpers for the E-commerce text chapters."""
from pathlib import Path
import hashlib
import unicodedata

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold

from src.text_duplicates import document_families
from src.text_preprocessing import (
    lexical_tokens, light_input, load_text_morphology, normalize_default, remove_stopwords,
)

LABELS = ("Household", "Books", "Clothing & Accessories", "Electronics")


def read_ecommerce(path: str | Path) -> pd.DataFrame:
    """Read the original headerless two-column CSV; preserve literal NA-like text.

    Only empty CSV fields become pd.NA. Whitespace-only strings stay unchanged.
    Read without names first so malformed extra columns cannot become a silent index.
    """
    frame = pd.read_csv(path, header=None, dtype="string", keep_default_na=False,
                        na_values=[""], encoding="utf-8", on_bad_lines="error")
    if frame.shape[1] != 2:
        raise ValueError(f"Expected two headerless columns, found {frame.shape[1]}")
    frame.columns = ["label", "text"]
    return frame


def canonical_key(text: str) -> str:
    """Fixed audit/group key: NFKC, lowercase, collapse whitespace; keep numbers/punctuation.

    NFKC may fold compatibility glyphs (e.g. full-width digits); it is not lossless.
    """
    return " ".join(unicodedata.normalize("NFKC", text).lower().split())


def duplicate_groups(frame: pd.DataFrame, keys: pd.Series) -> pd.DataFrame:
    """One row per non-null key; distinguish group size from redundant row count.

    Callers select eligible rows. Missing labels are excluded from distinct-label counts
    and are audited separately; a group conflicts only with >1 observed label.
    """
    keyed = frame.loc[keys.index, ["label"]].assign(key=keys)
    return keyed.groupby("key", sort=False, dropna=True).agg(
        rows=("label", "size"), labels=("label", "nunique"))


def clean_text_corpus(raw):
    """Assign CSV record IDs, remove unusable/conflicting rows and retain the first duplicate."""
    frame = raw[["label", "text"]].reset_index(drop=True).rename_axis("row_id").reset_index()
    flow = [{"step": "CSV gốc", "removed_rows": 0, "remaining_rows": len(frame)}]

    def remove(mask, step):
        nonlocal frame
        removed = int(mask.sum())
        frame = frame.loc[~mask].copy()
        flow.append({"step": step, "removed_rows": removed, "remaining_rows": len(frame)})

    remove(frame.text.isna() | frame.text.str.strip().eq("").fillna(False), "Văn bản thiếu hoặc rỗng")
    remove(~frame.label.isin(LABELS), "Nhãn thiếu hoặc không hợp lệ")
    frame["canonical_key"] = frame.text.map(canonical_key)
    groups = frame.groupby("canonical_key", sort=False).agg(
        rows=("row_id", "size"), labels=("label", "nunique"))
    conflicts = groups.loc[groups.labels.gt(1)].copy()
    remove(frame.canonical_key.isin(conflicts.index), "Toàn bộ nhóm trùng sau chuẩn hóa có xung đột nhãn")
    remove(frame.text.duplicated(keep="first"), "Bản trùng nguyên văn sau bản đầu tiên")
    remove(frame.canonical_key.duplicated(keep="first"), "Bản còn trùng sau chuẩn hóa, giữ bản đầu tiên")
    corpus = frame.sort_values("row_id").reset_index(drop=True)
    return corpus, pd.DataFrame(flow), conflicts


def choose_group_holdout(corpus, *, test_size, seed):
    """Select one of 128 seeded group splits by class counts, then by row count."""
    codes, classes = pd.factorize(corpus.label, sort=True)
    totals = np.bincount(codes)
    candidates = GroupShuffleSplit(n_splits=128, test_size=test_size, random_state=seed)
    scored = []
    for number, (train, test) in enumerate(candidates.split(corpus, groups=corpus.family_id)):
        class_counts = np.bincount(codes[test], minlength=len(classes))
        if np.all((class_counts > 0) & (class_counts < totals)):
            class_error = np.max(np.abs(class_counts / totals - test_size))
            size_error = abs(len(test) / len(corpus) - test_size)
            scored.append((class_error, size_error, number, train, test))
    if not scored:
        raise ValueError("No candidate holds out complete families with every label on both sides")
    _, _, draw, train, test = min(scored, key=lambda candidate: candidate[:3])
    return corpus.iloc[train].reset_index(drop=True), corpus.iloc[test].reset_index(drop=True), draw + 1


def make_text_protocol(raw, *, test_size=0.2, seed=42, stop_set=None, morph_functions=None):
    """Build families before the split, preserving raw text and labels on every kept row."""
    corpus, flow, conflicts = clean_text_corpus(raw)
    views = pd.DataFrame({
        "Đầu vào bốn tokenizer": corpus.text.map(light_input),
        "Chuỗi chuẩn hóa": corpus.text.map(normalize_default),
    })
    tokens = views["Chuỗi chuẩn hóa"].map(lexical_tokens)
    views["Chuỗi token mô hình"] = tokens.map(" ".join)
    if stop_set is not None:
        views["Bỏ từ dừng"] = tokens.map(lambda row: " ".join(remove_stopwords(row, stop_set)))
    for method, transform in (morph_functions or {}).items():
        views[method] = tokens.map(lambda row: " ".join(map(transform, row)))

    corpus["family_id"], pairs = document_families(
        views["Chuỗi token mô hình"], exact_views=[views[column] for column in views],
    )
    views.index = pd.Index(corpus.row_id, name="row_id")
    train, test, draw = choose_group_holdout(corpus, test_size=test_size, seed=seed)
    assert partition_overlap(train, test, views).eq(0).all()
    assert len(train) + len(test) == len(corpus)
    assert (corpus.family_id.iloc[pairs.reference_position].to_numpy()
            == corpus.family_id.iloc[pairs.query_position].to_numpy()).all()
    return {"corpus": corpus, "train": train, "test": test, "flow": flow, "conflicts": conflicts,
            "views": views, "near_pairs": pairs, "split_draw": draw}


def make_ecommerce_protocol(raw, nltk_dir, *, seed=42):
    """Use every fixed model input view included in the E-commerce experiments."""
    stop_set, morph_functions = load_text_morphology(nltk_dir)
    return make_text_protocol(raw, seed=seed, stop_set=stop_set, morph_functions=morph_functions)


def row_fingerprint(row_ids):
    """Hash sorted CSV record positions as little-endian int64 values."""
    return hashlib.sha256(np.sort(np.asarray(row_ids, dtype="<i8")).tobytes()).hexdigest()


def partition_overlap(fitting, evaluation, views):
    """Count shared row IDs, family IDs, canonical keys and actual input strings."""
    overlap = {
        "Mã dòng": len(set(fitting.row_id) & set(evaluation.row_id)),
        "Họ văn bản": len(set(fitting.family_id) & set(evaluation.family_id)),
        "Khóa chuẩn tắc": len(set(fitting.canonical_key) & set(evaluation.canonical_key)),
    }
    left, right = views.loc[fitting.row_id], views.loc[evaluation.row_id]
    overlap.update({column: len(set(left[column]) & set(right[column])) for column in views})
    return pd.Series(overlap, name="Số giá trị giao nhau")


def grouped_text_cv(train, views, *, seed=42):
    """Five stratified family folds shared by the text model comparisons."""
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    folds = list(splitter.split(train, train.label, train.family_id))
    records = []
    for number, (fitting, validation) in enumerate(folds, 1):
        left, right = train.iloc[fitting], train.iloc[validation]
        overlap = partition_overlap(left, right, views)
        assert overlap.eq(0).all()
        assert set(left.label) == set(right.label) == set(train.label)
        records.append({"Fold": number, "Dòng khớp": len(left), "Dòng xác thực": len(right),
                        **overlap.to_dict(), "SHA-256 xác thực": row_fingerprint(right.row_id)})
    assert np.array_equal(np.sort(np.concatenate([validation for _, validation in folds])), np.arange(len(train)))
    return folds, pd.DataFrame(records)
