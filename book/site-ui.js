// Nhãn giao diện bổ sung cho bản tĩnh của theme MyST.
const labels = new Map(Object.entries({
  'Breadcrumb': 'Đường dẫn trong sách',
  'Close Contents': 'Đóng mục lục chương',
  'Close Folder': 'Thu gọn nhóm chương',
  'Close Menu': 'Đóng menu',
  'Copy code to clipboard': 'Sao chép mã',
  'Document Outline': 'Mục lục chương',
  'Download': 'Tải xuống',
  'Downloads': 'Tải xuống',
  'Made with MyST': 'Dựng bằng MyST',
  'Navigation': 'Điều hướng',
  'Next': 'Chương sau',
  'On this page': 'Trong chương này',
  'Open Contents': 'Mở mục lục chương',
  'Open Folder': 'Mở nhóm chương',
  'Open Menu': 'Mở menu',
  'Output': 'Kết quả',
  'Previous': 'Chương trước',
  'Search': 'Tìm kiếm',
  'Search...': 'Tìm kiếm…',
  'Search the book...': 'Tìm trong sách…',
  'Source': 'Mã nguồn',
  'Table of Contents': 'Mục lục sách',
  'Toggle theme between light and dark mode': 'Đổi giao diện sáng hoặc tối',
}));

const themeText = [
  '.myst-dropdown-header', '.myst-top-nav-menu-button', '.myst-search-bar',
  '.myst-fm-downloads-button', '.myst-outline', '.myst-footer',
  '.myst-primary-sidebar-footer', '[role="dialog"]',
].join(', ');

function updateBook() {
  if (document.documentElement.lang !== 'vi') document.documentElement.lang = 'vi';
  for (const attribute of ['aria-label', 'title', 'placeholder']) {
    for (const node of document.querySelectorAll(`[${attribute}]`)) {
      const translation = labels.get(node.getAttribute(attribute));
      if (translation) node.setAttribute(attribute, translation);
    }
  }

  for (const element of document.querySelectorAll(themeText)) {
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const node = walker.currentNode;
      const text = node.data.trim();
      if (labels.has(text)) node.data = node.data.replace(text, labels.get(text));
    }
  }

  for (const image of document.querySelectorAll('main article img[src*="/_public/"][src$=".png"]')) {
    if (!image.alt || image.closest('a') || image.nextElementSibling?.classList.contains('report-figure-link')) continue;
    const link = document.createElement('a');
    link.className = 'report-figure-link';
    link.href = image.src;
    link.target = '_blank';
    link.rel = 'noopener';
    link.textContent = 'Mở hình gốc';
    link.setAttribute('aria-label', `Mở hình gốc trong thẻ mới. ${image.alt}`);
    image.after(link);
  }
}

let scheduled = false;
const observer = new MutationObserver(() => {
  if (scheduled) return;
  scheduled = true;
  requestAnimationFrame(() => {
    scheduled = false;
    updateBook();
  });
});

function startBook() {
  updateBook();
  observer.observe(document.body, {
    subtree: true, childList: true, characterData: true,
    attributeFilter: ['aria-label', 'title', 'placeholder'],
  });
}

// Để theme nối các sự kiện vào HTML trước khi chỉnh nhãn và thêm liên kết ảnh.
window.addEventListener('load', () => {
  requestAnimationFrame(() => {
    if ('requestIdleCallback' in window) window.requestIdleCallback(startBook, {timeout: 1500});
    else requestAnimationFrame(startBook);
  });
});
