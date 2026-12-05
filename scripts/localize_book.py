"""Đặt ngôn ngữ tiếng Việt và giữ đường dẫn đến các mục đã gộp."""

from html import escape
from pathlib import Path
import re

OLD_PAGES = {
    "appendix": ("preprocessing", "imputation-six-features"),
    "text-rubric-audit": ("rubric-audit", "van-ban"),
}
UI_SCRIPT = Path(__file__).resolve().parents[1] / "book/site-ui.js"


def localize_book(site):
    """Đọc tiền tố URL từ bản HTML đã dựng và kiểm tra cả mục đích của chuyển hướng."""
    pages = {page: page.read_text(encoding="utf-8") for page in sorted(site.rglob("index.html"))}
    root = site / "index.html"
    if root not in pages:
        raise ValueError("Dựng HTML bằng jupyter book build --html trước.")

    # BASE_URL có thể đã chỉ được đặt trong tiến trình dựng sách.
    style = re.search(r'<link\b[^>]*\bhref="((?:/[^/"][^"]*)?)/myst-theme\.css"', pages[root])
    if not style:
        raise ValueError(f"Không tìm thấy URL bảng kiểu của sách trong {root}.")
    base_url = style.group(1).rstrip("/")
    script = f'<script type="module" src="{escape(base_url, quote=True)}/{UI_SCRIPT.name}"></script>'

    for new_slug, section in OLD_PAGES.values():
        page = site / new_slug / "index.html"
        if not re.search(rf'<[^>]*\sid="{re.escape(section)}"', pages.get(page, "")):
            raise ValueError(f"Không tìm thấy mục {section} trong {page}.")

    for page, html in pages.items():
        html_vi, count = re.subn(r'(<html\b[^>]*\blang=")[^"]+(")', r"\g<1>vi\2", html, count=1)
        if count != 1:
            raise ValueError(f"Không tìm thấy thuộc tính lang trong {page}.")
        if script not in html_vi:
            html_vi = html_vi.replace("</head>", f"{script}</head>", 1)
        page.write_text(html_vi, encoding="utf-8")

    (site / UI_SCRIPT.name).write_text(UI_SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")

    for old_slug, (new_slug, section) in OLD_PAGES.items():
        url = escape(f"{base_url}/{new_slug}/#{section}", quote=True)
        old_page = site / old_slug / "index.html"
        old_page.parent.mkdir(exist_ok=True)
        old_page.write_text(
            f'<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0; url={url}">'
            f'<title>Tiền xử lý dữ liệu</title></head><body>'
            f'<p><a href="{url}">Đọc nội dung đã chuyển</a></p></body></html>\n',
            encoding="utf-8",
        )


if __name__ == "__main__":
    try:
        localize_book(Path("_build/html"))
    except ValueError as error:
        raise SystemExit(str(error)) from error
