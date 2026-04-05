import csv
import math
import re
from collections import Counter
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "docs"
DATA_DIR = ROOT_DIR / "data"
WORD_DIR = DOCS_DIR / "word_reports"


REPORT_SOURCES = [
    (
        DOCS_DIR / "report_exp1_bilibili.md",
        WORD_DIR / "实验1_Bilibili_最终稿.docx",
        "实验1报告",
        "Bilibili 视频数据简单爬虫",
        [
            "图1-1 目标页面或接口分析截图",
            "图1-2 爬虫脚本运行成功的终端截图",
            "图1-3 sample_videos.csv 数据截图",
            "图1-4 爬虫源码关键位置截图",
        ],
    ),
    (
        DOCS_DIR / "report_exp2_bilibili.md",
        WORD_DIR / "实验2_Bilibili_最终稿.docx",
        "实验2报告",
        "Bilibili 视频数据反爬处理",
        [
            "图2-1 请求头与 Referer 设置截图",
            "图2-2 重试和随机延时代码截图",
            "图2-3 批量抓取运行终端截图",
            "图2-4 大样本 CSV 数据截图",
        ],
    ),
    (
        DOCS_DIR / "report_exp3_bilibili.md",
        WORD_DIR / "实验3_Bilibili_最终稿.docx",
        "实验3报告",
        "Bilibili 视频数据可视化网站",
        [
            "图3-1 首页概览截图",
            "图3-2 数据列表页截图",
            "图3-3 筛选结果页截图",
            "图3-4 视频详情页截图",
            "图3-5 图表分析页截图",
            "图3-6 网站运行终端截图",
        ],
    ),
]


def set_paragraph_font(paragraph, size=12, bold=False):
    for run in paragraph.runs:
        run.font.name = "Times New Roman"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        run.font.size = Pt(size)
        run.bold = bold


def configure_document(document: Document):
    section = document.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)

    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(12)

    for style_name, size in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)]:
        style_obj = document.styles[style_name]
        style_obj.font.name = "Times New Roman"
        style_obj._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style_obj.font.size = Pt(size)
        style_obj.font.bold = True


def add_cover(document: Document, report_name: str, report_title: str):
    p1 = document.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("WEB数据管理课程实验报告")
    r1.bold = True
    r1.font.size = Pt(20)
    r1.font.name = "Times New Roman"
    r1._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

    p2 = document.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.space_after = Pt(18)
    r2 = p2.add_run(report_name)
    r2.bold = True
    r2.font.size = Pt(18)
    r2.font.name = "Times New Roman"
    r2._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

    p3 = document.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.space_after = Pt(24)
    r3 = p3.add_run(report_title)
    r3.font.size = Pt(16)
    r3.font.name = "Times New Roman"
    r3._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    table = document.add_table(rows=4, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    labels = ["姓名", "学号", "班级", "指导教师"]
    for row_index, label in enumerate(labels):
        table.cell(row_index, 0).text = label
        table.cell(row_index, 1).text = "____________________"

    document.add_paragraph()


def add_markdown_body(document: Document, markdown_text: str):
    paragraph_buffer = []

    def flush_paragraph():
        nonlocal paragraph_buffer
        if not paragraph_buffer:
            return
        text = " ".join(item.strip() for item in paragraph_buffer if item.strip()).strip()
        paragraph_buffer = []
        if not text:
            return
        paragraph = document.add_paragraph(text)
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
        paragraph.paragraph_format.line_spacing = 1.5
        set_paragraph_font(paragraph, size=12)

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            flush_paragraph()
            continue

        if line.startswith("# "):
            flush_paragraph()
            continue

        if line.startswith("## "):
            flush_paragraph()
            document.add_paragraph(line[3:].strip(), style="Heading 1")
            continue

        if re.match(r"^\d+\.\s+", line):
            flush_paragraph()
            p = document.add_paragraph(style="List Number")
            p.add_run(re.sub(r"^\d+\.\s+", "", line))
            set_paragraph_font(p, size=12)
            continue

        if line.startswith("- "):
            flush_paragraph()
            p = document.add_paragraph(style="List Bullet")
            p.add_run(line[2:].strip())
            set_paragraph_font(p, size=12)
            continue

        paragraph_buffer.append(line)

    flush_paragraph()


def add_image_placeholders(document: Document, items):
    document.add_paragraph("建议补充图片", style="Heading 1")
    intro = document.add_paragraph(
        "以下图片建议按图号插入正文对应位置；每张图都应写清楚图号和图名。"
    )
    intro.paragraph_format.first_line_indent = Cm(0.74)
    intro.paragraph_format.line_spacing = 1.5
    set_paragraph_font(intro, size=12)

    for item in items:
        p = document.add_paragraph(style="List Number")
        p.add_run(item)
        set_paragraph_font(p, size=12)
        placeholder = document.add_paragraph(f"【在此插入：{item}】")
        placeholder.alignment = WD_ALIGN_PARAGRAPH.CENTER
        placeholder.paragraph_format.line_spacing = 1.5
        set_paragraph_font(placeholder, size=11, bold=True)


def add_footer_page_number(document: Document):
    section = document.sections[0]
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_paragraph_font(p, size=10)


def load_stats():
    path = DATA_DIR / "sample_videos.csv"
    with path.open("r", encoding="utf-8-sig", newline="") as fp:
        rows = list(csv.DictReader(fp))

    total = len(rows)
    total_views = sum(int(r["view_count"]) for r in rows)
    total_likes = sum(int(r["like_count"]) for r in rows)
    avg_duration = sum(int(r["duration_seconds"]) for r in rows) / total if total else 0
    text_volume = sum(len(r["description"]) for r in rows)
    top_categories = Counter(r["category"] for r in rows).most_common(5)
    return {
        "total": total,
        "total_views": total_views,
        "total_likes": total_likes,
        "avg_duration_seconds": round(avg_duration, 2),
        "avg_duration_mmss": f"{int(avg_duration)//60:02d}:{int(avg_duration)%60:02d}",
        "text_volume": text_volume,
        "top_categories": top_categories,
    }


def append_data_summary(document: Document, stats):
    document.add_paragraph("附加数据摘要", style="Heading 1")
    summary_lines = [
        f"当前数据总量：{stats['total']} 条",
        f"总播放量：{stats['total_views']}",
        f"总点赞量：{stats['total_likes']}",
        f"平均时长：{stats['avg_duration_mmss']}",
        f"描述文本总字符量：{stats['text_volume']}",
        "最高频分区：" + "、".join(f"{name}（{count}）" for name, count in stats["top_categories"]),
    ]
    for line in summary_lines:
        p = document.add_paragraph(style="List Bullet")
        p.add_run(line)
        set_paragraph_font(p, size=12)


def generate_docx(source_path: Path, output_path: Path, report_name: str, report_title: str, image_items, stats):
    document = Document()
    configure_document(document)
    add_cover(document, report_name, report_title)
    markdown_text = source_path.read_text(encoding="utf-8")
    add_markdown_body(document, markdown_text)
    append_data_summary(document, stats)
    add_image_placeholders(document, image_items)
    add_footer_page_number(document)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)


def generate_image_checklist_docx(output_path: Path):
    document = Document()
    configure_document(document)
    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Bilibili 实验报告图片补充清单")
    run.bold = True
    run.font.size = Pt(18)
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")

    body = (DOCS_DIR / "image_checklist_bilibili.md").read_text(encoding="utf-8")
    add_markdown_body(document, body)
    add_footer_page_number(document)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)


def main():
    stats = load_stats()
    for source_path, output_path, report_name, report_title, image_items in REPORT_SOURCES:
        generate_docx(source_path, output_path, report_name, report_title, image_items, stats)

    generate_image_checklist_docx(WORD_DIR / "Bilibili_图片补充清单.docx")
    print(f"Generated Word reports in {WORD_DIR}")


if __name__ == "__main__":
    main()
