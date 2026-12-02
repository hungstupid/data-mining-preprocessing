"""Small fixtures for headerless parsing and audit counts, independent of private data."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.text_data import (LABELS, canonical_key, duplicate_groups, grouped_text_cv,
                           make_text_protocol, partition_overlap, read_ecommerce)


class TextSourceTests(unittest.TestCase):
    def test_headerless_first_record_and_literal_na_survive(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            path.write_text('Household,"first, product"\nBooks,NA\nElectronics,\n', encoding="utf-8")
            frame = read_ecommerce(path)
        self.assertEqual(frame.shape, (3, 2))
        self.assertEqual(frame.iloc[0].tolist(), ["Household", "first, product"])
        self.assertEqual(frame.iloc[1].text, "NA")
        self.assertTrue(pd.isna(frame.iloc[2].text))

    def test_extra_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            path.write_text("Household,text,extra\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_ecommerce(path)

    def test_groups_excess_conflicts_and_canonical_boundaries(self):
        frame = pd.DataFrame({"label": ["A", "A", "B", "A", "A"],
                              "text": ["USB 3!", "USB 3!", "USB 3!", " usb ３! ", "USB 4!"]})
        exact = duplicate_groups(frame, frame.text)
        canonical = duplicate_groups(frame, frame.text.map(canonical_key))
        self.assertEqual(int(exact.rows.gt(1).sum()), 1)
        self.assertEqual(int((exact.rows - 1).sum()), 2)
        self.assertEqual(int(exact.labels.gt(1).sum()), 1)
        self.assertEqual(int((canonical.rows - 1).sum()), 3)
        self.assertEqual(canonical_key(" USB\t３! "), "usb 3!")
        self.assertNotEqual(canonical_key("USB 3!"), canonical_key("USB 4!"))
        self.assertNotEqual(canonical_key("USB 3!"), canonical_key("USB 3?"))


class TextProtocolTests(unittest.TestCase):
    def test_input_equality_and_jaccard_families_precede_holdout_and_cv(self):
        description = "aluminum adjustable ergonomic modular wireless optical keyboard personalized protector"
        records = [
            ("Electronics", description + " dark"),
            ("Electronics", description + " darker"),
            ("Household", f"<b>{description} dark</b>"),
            ("Books", "acorns"),
            ("Household", "the acorn"),
            ("Household", "acorn"),
        ]
        records.extend((label, f"{label} unrelated item {i} category {i*i}")
                       for label in LABELS for i in range(12))
        raw = pd.DataFrame(records, columns=["label", "text"], dtype="string")
        result = make_text_protocol(raw, stop_set={"the"},
                                    morph_functions={"Fixture stemmer": lambda t: t.removesuffix("s")})
        corpus = result["corpus"].set_index("row_id")
        self.assertEqual(corpus.loc[[0, 1, 2], "family_id"].nunique(), 1)
        self.assertEqual(corpus.loc[[3, 4, 5], "family_id"].nunique(), 1)
        self.assertNotEqual(corpus.loc[0, "family_id"], corpus.loc[3, "family_id"])
        self.assertIn((0, 1), set(zip(result["near_pairs"].reference_position,
                                     result["near_pairs"].query_position)))
        train, test, views = result["train"], result["test"], result["views"]
        self.assertTrue(partition_overlap(train, test, views).eq(0).all())
        folds, audit = grouped_text_cv(train, views)
        _, second_audit = grouped_text_cv(train, views)
        pd.testing.assert_frame_equal(audit, second_audit)
        self.assertEqual(sorted(i for _, validation in folds for i in validation), list(range(len(train))))

    def test_conflicts_removed_whole_dedup_before_reproducible_split(self):
        descriptions = ("product 1", "product 2", "refurbished display panel")
        records=[(label,f"{label} {description}") for label in LABELS for description in descriptions]
        records += [("Household","Household product 1"),("Household"," HOUSEHOLD  product ２ "),
                    ("Books","CONFLICT 3"),("Electronics"," conflict ３ "),
                    ("Books"," "),("Books",None),("invalid","valid-looking description")]
        raw=pd.DataFrame(records,columns=["label","text"],dtype="string")
        snapshot=raw.copy(deep=True)
        first=make_text_protocol(raw,test_size=1/3,seed=42)
        second=make_text_protocol(raw,test_size=1/3,seed=42)
        self.assertEqual(first["flow"].removed_rows.tolist(),[0,2,1,2,1,1])
        self.assertEqual(len(first["conflicts"]),1)
        self.assertEqual(len(first["corpus"]),12)
        self.assertNotIn("conflict 3",set(first["corpus"].canonical_key))
        self.assertEqual(first["train"].row_id.tolist(),second["train"].row_id.tolist())
        self.assertTrue(set(first["train"].row_id).isdisjoint(first["test"].row_id))
        self.assertTrue(set(first["train"].canonical_key).isdisjoint(first["test"].canonical_key))
        self.assertEqual(set(first["test"].label),set(LABELS))
        self.assertTrue(first["corpus"].text.is_unique)
        self.assertEqual(first["corpus"].iloc[0].row_id,0)
        pd.testing.assert_frame_equal(raw,snapshot)
        for row in first["corpus"].itertuples():
            self.assertEqual(row.text,raw.iloc[row.row_id].text)


if __name__ == "__main__":
    unittest.main()
