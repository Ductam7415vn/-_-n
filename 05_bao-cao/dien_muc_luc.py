#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Điền sẵn mục lục (kết quả của trường TOC) trong DoAnTotNghiep_NguyenDucTam.docx từ bookmark của bản PDF đã xuất.

Google Docs và một số trình xem không cập nhật trường TOC, nên chỉ thấy dòng nhắc "Update Field". Script giữ nguyên mã
trường (Word vẫn cập nhật lại khi mở vì settings có updateFields) và thay phần kết quả bằng các mục cấp 1–3 kèm số trang
lấy từ PDF do Gotenberg/LibreOffice xuất, nơi số trang vật lý trùng số trang in ở chân trang.

Chạy sau ghep_luan_van.py và bước xuất PDF (cần pypdf):
    python3 05_bao-cao/dien_muc_luc.py
"""
import os
import re
import shutil
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(HERE, "DoAnTotNghiep_NguyenDucTam.docx")
PDF = os.path.join(HERE, "DoAnTotNghiep_NguyenDucTam.pdf")
TEXT_WIDTH = 11906 - 1701 - 1134
INDENT = 284
FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/>'


def page_labels(reader):
    """Số trang in ở chân trang (i, ii, … ở phần đầu; 1, 2, … từ Chương 1), đọc từ dòng chữ thấp nhất của mỗi trang."""
    labels = []
    for page in reader.pages:
        parts = []
        page.extract_text(visitor_text=lambda text, cm, tm, *_: parts.append((tm[5], text.strip())))
        nums = [(y, t) for y, t in parts if re.fullmatch(r"\d+|[ivxlc]+", t)]
        labels.append(min(nums)[1] if nums else "")
    return labels


def outline_entries(reader, labels):
    entries = []

    def walk(items, level):
        for item in items:
            if isinstance(item, list):
                walk(item, level + 1)
            elif level <= 2:
                entries.append((level, item["/Title"].strip(), labels[reader.get_destination_page_number(item)]))

    walk(reader.outline, 0)
    return entries


def caption_pages(reader, labels):
    """Trang của từng chú thích hình/bảng trong thân bài: dòng bắt đầu bằng "Hình x.y. " hoặc "Bảng x.y. "."""
    pages = {}
    for page, label in zip(reader.pages, labels):
        if not label.isdigit():
            continue
        for line in page.extract_text().splitlines():
            m = re.match(r"\s*((?:Hình|Bảng) \d+\.\d+)\. ", line)
            if m:
                pages.setdefault(m.group(1), label)
    return pages


def fill_lists(xml, pages):
    """Thêm số trang (tab chấm dẫn) vào các dòng của DANH MỤC HÌNH VẼ và DANH MỤC BẢNG ở phần đầu."""
    end_front = re.search(r'<w:pStyle w:val="Heading1"/>(?:(?!</w:p>).)*?>Chương 1\. ', xml, re.S).start()
    missing = []

    def sub(m):
        para = m.group(0)
        text = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", para))
        key = re.match(r"((?:Hình|Bảng) \d+\.\d+)\. ", text)
        if not key or "<w:tab/>" in para or m.start() > end_front:
            return para
        if key.group(1) not in pages:
            missing.append(key.group(1))
            return para
        rpr = re.search(r"<w:rPr>.*?</w:rPr>", para, re.S)
        rpr = rpr.group(0) if rpr else ""
        tabs = f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{TEXT_WIDTH}"/></w:tabs>'
        if "<w:pPr>" in para:
            para = re.sub(r"(<w:pPr>(?:<w:pStyle [^>]*/>)?)", r"\1" + tabs, para, count=1)
        else:
            para = re.sub(r"(<w:p(?: [^>]*)?>)", r"\1<w:pPr>" + tabs + "</w:pPr>", para, count=1)
        return para[:-len("</w:p>")] + f"<w:r>{rpr}<w:tab/></w:r><w:r>{rpr}<w:t>{pages[key.group(1)]}</w:t></w:r></w:p>"

    xml = re.sub(r"<w:p(?: [^>]*)?>(?:(?!</w:p>).)*?</w:p>", sub, xml, flags=re.S)
    if missing:
        print("Không tìm thấy trang của:", ", ".join(missing))
    return xml


def entry_runs(level, title, page):
    bold = "<w:b/>" if level == 0 else ""
    rpr = f"<w:rPr>{FONT}{bold}<w:sz w:val=\"26\"/></w:rPr>"
    return (f"<w:r>{rpr}<w:t xml:space=\"preserve\">{escape(title)}</w:t></w:r>"
            f"<w:r>{rpr}<w:tab/></w:r><w:r>{rpr}<w:t>{page}</w:t></w:r>")


def entry_ppr(level):
    return (f"<w:pPr><w:tabs><w:tab w:val=\"right\" w:leader=\"dot\" w:pos=\"{TEXT_WIDTH}\"/></w:tabs>"
            f"<w:spacing w:before=\"0\" w:after=\"0\" w:line=\"288\" w:lineRule=\"auto\"/>"
            f"<w:ind w:left=\"{level * INDENT}\" w:right=\"567\"/></w:pPr>")


def build_toc(entries, instr_runs):
    paras = []
    last = len(entries) - 1
    for n, (level, title, page) in enumerate(entries):
        head = instr_runs + '<w:r><w:fldChar w:fldCharType="separate"/></w:r>' if n == 0 else ""
        tail = '<w:r><w:fldChar w:fldCharType="end"/></w:r>' if n == last else ""
        paras.append(f"<w:p>{entry_ppr(level)}{head}{entry_runs(level, title, page)}{tail}</w:p>")
    return "".join(paras)


def main():
    reader = PdfReader(PDF)
    labels = page_labels(reader)
    entries = outline_entries(reader, labels)
    if not entries:
        sys.exit("PDF không có bookmark — xuất lại PDF bằng Gotenberg trước.")
    with zipfile.ZipFile(DOCX) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    m = re.search(r'<w:p>(?:(?!</w:p>).)*?<w:instrText[^>]*>TOC [^<]*</w:instrText>.*?</w:p>', xml, re.S)
    if not m:
        sys.exit("Không tìm thấy trường TOC trong document.xml.")
    instr = re.search(r'(<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText[^>]*>TOC [^<]*</w:instrText></w:r>)',
                      m.group(0))
    xml = xml[:m.start()] + build_toc(entries, instr.group(1)) + xml[m.end():]
    xml = fill_lists(xml, caption_pages(reader, labels))

    fd, tmp = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    with zipfile.ZipFile(DOCX) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = xml.encode("utf-8") if info.filename == "word/document.xml" else src.read(info.filename)
            dst.writestr(info, data)
    shutil.move(tmp, DOCX)
    print(f"Đã điền {len(entries)} mục vào mục lục: {DOCX}")


if __name__ == "__main__":
    main()
