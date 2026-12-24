"""Builds the PDF report of one sample."""
from datetime import datetime, timezone
from pathlib import Path

from fpdf import FPDF
from fpdf.fonts import FontFace

FONTS = Path(__file__).with_name("fonts")

INK = (23, 38, 43)
MUTED = (85, 103, 109)
LINE = (190, 203, 206)
ACCENT = (11, 95, 107)
OK = (23, 102, 58)
BAD = (161, 29, 29)


def number(value):
    return f"{value:.10g}"


def limits_text(low, high):
    if low is not None and high is not None:
        return f"{number(low)} to {number(high)}"
    if high is not None:
        return f"max {number(high)}"
    if low is not None:
        return f"min {number(low)}"
    return "none"


def conclusion(results):
    failed = [r["name"] for r in results if r["status"] != "OK"]
    if failed:
        return (f"{len(failed)} of {len(results)} results out of limits: "
                f"{', '.join(failed)}.")
    return f"All tested parameters ({len(results)}) are within limits."


class Report(FPDF):
    def __init__(self, footer_text):
        super().__init__(format="A4")
        self.footer_text = footer_text
        # The built-in PDF fonts have no č, ć or đ, so we bring our own.
        self.add_font("DejaVu", "", FONTS / "DejaVuSans.ttf")
        self.add_font("DejaVu", "B", FONTS / "DejaVuSans-Bold.ttf")
        self.set_margins(20, 18)
        self.set_auto_page_break(True, margin=24)

    def footer(self):                       # fpdf2 calls this on every page
        self.set_y(-16)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(*MUTED)
        self.cell(0, 5, self.footer_text)
        self.set_x(self.l_margin)
        self.cell(0, 5, f"Page {self.page_no()} of {{nb}}", align="R")

    def line_of_text(self, text, size=10, style="", color=INK, space=0):
        self.set_font("DejaVu", style, size)
        self.set_text_color(*color)
        self.multi_cell(0, size * 0.55, text, align="L",
                        new_x="LMARGIN", new_y="NEXT")
        self.ln(space)

    def data_table(self, headings, rows, widths, align, status_column=None):
        self.set_font("DejaVu", "", 9)
        self.set_text_color(*INK)
        self.set_draw_color(*LINE)
        with self.table(
            col_widths=widths, text_align=align, line_height=5, padding=1.5,
            borders_layout="HORIZONTAL_LINES",
            headings_style=FontFace(emphasis="BOLD", color=MUTED),
        ) as table:
            table.row(headings)
            for cells in rows:
                row = table.row()
                for i, cell in enumerate(cells):
                    style = None
                    if i == status_column:
                        style = FontFace(emphasis="BOLD",
                                         color=OK if cell == "OK" else BAD)
                    row.cell(cell, style=style)
        self.ln(8)


def build_report(sample, results, corrections, created_by):
    """Return the report as bytes, ready to be sent or saved."""
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pdf = Report(f"{sample['code']}, created {created_at} by {created_by}")
    pdf.set_title(f"Test report {sample['code']}")
    pdf.add_page()

    pdf.line_of_text("Mini LIMS", 10, "B", ACCENT, space=2)
    pdf.line_of_text(f"Test report {sample['code']}", 18, "B", space=4)
    pdf.line_of_text(f"Location: {sample['location']}")
    pdf.line_of_text(f"Collected: {sample['collected_at'].replace('T', ' ')}")
    pdf.line_of_text(f"Received by: {sample['received_by']}", space=7)

    pdf.line_of_text("Results", 12, "B", space=2)
    pdf.data_table(
        ["Parameter", "Value", "Unit", "Limits", "Status"],
        [[r["name"], number(r["value"]), r["unit"],
          limits_text(r["min_limit"], r["max_limit"]), r["status"]]
         for r in results],
        widths=(50, 24, 40, 32, 24),
        align=("LEFT", "RIGHT", "LEFT", "LEFT", "LEFT"),
        status_column=4,
    )
    failed = any(r["status"] != "OK" for r in results)
    pdf.line_of_text(conclusion(results), 10, "B", BAD if failed else OK, space=2)
    pdf.line_of_text(
        "Limits: Croatian drinking water ordinance, NN 64/2023, Annex I. "
        "The report covers only the sample and the parameters listed above.",
        8, color=MUTED, space=8)

    if corrections:
        pdf.line_of_text("Corrections", 12, "B", space=2)
        pdf.data_table(
            ["Time (UTC)", "Parameter", "Change", "By", "Reason"],
            [[c["changed_at"], c["name"],
              f"{number(c['old_value'])} to {number(c['new_value'])}",
              c["changed_by"], c["reason"]]
             for c in corrections],
            widths=(40, 40, 28, 20, 42),
            align="LEFT",
        )
    return bytes(pdf.output())
