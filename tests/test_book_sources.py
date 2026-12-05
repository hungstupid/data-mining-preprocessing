import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import nbformat

from scripts.localize_book import localize_book


ROOT = Path(__file__).resolve().parents[1]


class BookSourceTests(unittest.TestCase):
    def test_repaired_formula_commands_and_delimiters(self):
        for chapter, formulas in {
            "01_eda": [
                r"\bar{x})^2}", r"Z_{\mathrm{skew}}^2+Z_{\mathrm{kurt}}^2",
                r"$r=\operatorname{cov}(X,Y)/(s_Xs_Y)$",
            ],
            "03_outliers": [r"D=\sup_x\left|\widehat F(x)-\widehat G(x)\right|"],
        }.items():
            notebook = nbformat.read(ROOT / f"book/tabular/{chapter}.ipynb", as_version=4)
            markdown = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "markdown")
            with self.subTest(chapter=chapter):
                self.assertEqual(markdown.count("\n$$\n") % 2, 0)
                for formula in formulas:
                    self.assertIn(formula, markdown)

    def test_prose_has_no_hidden_control_characters(self):
        control = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
        paths = [*ROOT.glob("*.md"), *(ROOT / "book").rglob("*.md")]
        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertNotRegex(path.read_text(encoding="utf-8"), control)
        for path in (ROOT / "book").rglob("*.ipynb"):
            notebook = nbformat.read(path, as_version=4)
            for i, cell in enumerate(notebook.cells, start=1):
                if cell.cell_type == "markdown":
                    with self.subTest(path=path.relative_to(ROOT), cell=i):
                        self.assertNotRegex(cell.source, control)

    def test_localizer_uses_the_base_of_the_build(self):
        for base in ("", "/data-mining-preprocessing"):
            with self.subTest(base=base), TemporaryDirectory() as directory:
                site = Path(directory)
                root, appendix = self.make_pages(site, base)
                localize_book(site)
                localize_book(site)
                html = root.read_text(encoding="utf-8")
                self.assertIn('<html lang="vi">', html)
                self.assertEqual(html.count(f'src="{base}/site-ui.js"'), 1)
                self.assertTrue((site / "site-ui.js").is_file())
                self.assertIn('<html lang="vi">', appendix.read_text(encoding="utf-8"))
                old = (site / "appendix/index.html").read_text(encoding="utf-8")
                url = f"{base}/preprocessing/#imputation-six-features"
                self.assertIn(f'url={url}"', old)
                self.assertIn(f'href="{url}"', old)

    def test_localizer_detects_a_missing_section(self):
        with TemporaryDirectory() as directory:
            site = Path(directory)
            _, appendix = self.make_pages(site, "")
            appendix.write_text('<html lang="en">', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "imputation-six-features"):
                localize_book(site)

    @staticmethod
    def make_pages(site, base):
        root = site / "index.html"
        root.write_text(f'<html lang="en"><head><link rel="stylesheet" href="{base}/myst-theme.css"/></head>', encoding="utf-8")
        for slug, section in [("preprocessing", "imputation-six-features"), ("rubric-audit", "van-ban")]:
            page = site / slug / "index.html"
            page.parent.mkdir()
            page.write_text(f'<html lang="en"><head></head><h2 id="{section}">Mục</h2>', encoding="utf-8")
        return root, site / "preprocessing/index.html"
