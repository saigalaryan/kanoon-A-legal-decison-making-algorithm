from __future__ import annotations

import io
import textwrap
from datetime import datetime
from xml.sax.saxutils import escape

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ModuleNotFoundError:
    arabic_reshaper = None
    get_display = None

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
except ModuleNotFoundError:
    colors = A4 = getSampleStyleSheet = pdfmetrics = TTFont = Paragraph = SimpleDocTemplate = Spacer = Table = TableStyle = None

from schemas import AnalyzeResponse


class PDFReportGenerator:
    def _has_arabic_script(self, value: str) -> bool:
        return any("\u0600" <= char <= "\u06ff" for char in str(value or ""))

    def _report_has_arabic_script(self, analysis: AnalyzeResponse) -> bool:
        values = [
            analysis.crime_type,
            analysis.legal_analysis,
            *analysis.dos,
            *analysis.donts,
            *analysis.time_sensitive_actions,
            *analysis.evidence_to_preserve,
            *analysis.applicable_rights,
            analysis.expected_process,
            analysis.typical_punishment,
            analysis.bail_information,
        ]
        return any(self._has_arabic_script(value) for value in values)

    def _display_text(self, value) -> str:
        text = str(value or "")
        if self._has_arabic_script(text) and arabic_reshaper is not None and get_display is not None:
            return get_display(arabic_reshaper.reshape(text))
        return text

    def _unicode_font_name(self, prefer_arabic: bool = False) -> str | None:
        if pdfmetrics is None or TTFont is None:
            return None
        arabic_fonts = [
            (r"C:\Windows\Fonts\arial.ttf", "ArialUnicodeArabic", None),
            (r"C:\Windows\Fonts\tahoma.ttf", "TahomaArabic", None),
            (r"C:\Windows\Fonts\segoeui.ttf", "SegoeUIArabic", None),
        ]
        indic_fonts = [
            (r"C:\Windows\Fonts\Nirmala.ttc", "NirmalaText", 3),
            (r"C:\Windows\Fonts\Nirmala.ttc", "NirmalaUI", 0),
            (r"C:\Windows\Fonts\Nirmala.ttf", "Nirmala", None),
            (r"C:\Windows\Fonts\NirmalaS.ttf", "NirmalaSemilight", None),
            (r"C:\Windows\Fonts\mangal.ttf", "Mangal", None),
            (r"C:\Windows\Fonts\arialuni.ttf", "ArialUnicode", None),
        ]
        for path, name, subfont_index in (arabic_fonts + indic_fonts if prefer_arabic else indic_fonts + arabic_fonts):
            try:
                pdfmetrics.getFont(name)
                return name
            except Exception:
                pass
            try:
                if subfont_index is None:
                    pdfmetrics.registerFont(TTFont(name, path))
                else:
                    pdfmetrics.registerFont(TTFont(name, path, subfontIndex=subfont_index))
                return name
            except Exception:
                continue
        return None

    def generate(self, analysis: AnalyzeResponse, language: str) -> bytes:
        if SimpleDocTemplate is None:
            return self._minimal_pdf(analysis)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            title=f"KANOON Report {analysis.analysis_id}",
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=36,
        )
        styles = getSampleStyleSheet()
        unicode_font = self._unicode_font_name(self._report_has_arabic_script(analysis))
        if unicode_font:
            for style in styles.byName.values():
                style.fontName = unicode_font
        body = styles["BodyText"]
        normal = styles["Normal"]
        small = styles["Normal"]

        def p(value, style=body):
            return Paragraph(escape(self._display_text(value)), style)

        def bullet(value):
            return Paragraph(f"- {escape(self._display_text(value))}", body)

        section_rows = [[p("Section", normal), p("Description", normal)]]
        for section, description in zip(analysis.ipc_sections, analysis.ipc_descriptions):
            section_rows.append([p(section, normal), p(description, normal)])

        story = [
            Paragraph("KANOON Legal Crime Analysis Report", styles["Title"]),
            p(f"Case reference: {analysis.analysis_id} | Date: {datetime.utcnow().isoformat()} UTC", normal),
            Spacer(1, 12),
            Paragraph(f"Verdict: {'Crime detected' if analysis.is_crime else 'Not confirmed as crime'}", styles["Heading2"]),
            p(f"Crime type: {analysis.crime_type} | Severity: {analysis.severity} | Confidence: {analysis.confidence:.2f}", normal),
            p(analysis.legal_analysis),
            Spacer(1, 12),
            Paragraph("Applicable Sections", styles["Heading2"]),
        ]
        story.append(Table(section_rows, colWidths=[90, 430], style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ])))
        for heading, items in [
            ("Legal DOs", analysis.dos), ("Legal DON'Ts", analysis.donts), ("Time-sensitive actions", analysis.time_sensitive_actions),
            ("Evidence to preserve", analysis.evidence_to_preserve), ("Applicable rights", analysis.applicable_rights),
        ]:
            story += [Spacer(1, 10), Paragraph(heading, styles["Heading2"])]
            story += [bullet(item) for item in items]
        case_rows = [[p("Case", small), p("Year", small), p("Court", small), p("Outcome", small)]]
        for case in analysis.similar_cases[:15]:
            case_rows.append([
                p(case.case_name, small),
                p(case.year, small),
                p(case.court, small),
                p(case.outcome, small),
            ])
        story += [
            Spacer(1, 10),
            Paragraph("Similar Real Cases", styles["Heading2"]),
            Table(
                case_rows,
                colWidths=[220, 45, 135, 120],
                style=TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]),
            ),
            Spacer(1, 10),
            Paragraph("Emergency contacts: Police 100 | Women 1091 | Cyber 1930 | Child 1098 | Emergency 112", styles["Normal"]),
            Paragraph("Disclaimer: This report is informational and is not a substitute for advice from a qualified lawyer.", styles["Italic"]),
        ]
        doc.build(story)
        return buffer.getvalue()

    def _minimal_pdf(self, analysis: AnalyzeResponse) -> bytes:
        raw_lines = [
            "KANOON Legal Crime Analysis Report",
            f"Case reference: {analysis.analysis_id}",
            f"Date: {datetime.utcnow().isoformat()} UTC",
            "",
            f"Crime type: {analysis.crime_type}",
            f"Severity: {analysis.severity}",
            f"Confidence: {analysis.confidence:.2f}",
            f"Sections: {', '.join(analysis.ipc_sections)}",
            "",
            "Legal analysis:",
            analysis.legal_analysis,
            "",
            "Case references:",
            *[
                f"- {case.case_name} ({case.year}, {case.court}) - {case.summary}"
                for case in analysis.similar_cases[:6]
            ],
            "",
            "Actions:",
            *[f"- {item}" for item in analysis.dos[:8]],
            "",
            "Evidence to preserve:",
            *[f"- {item}" for item in analysis.evidence_to_preserve[:8]],
            "",
            "Applicable rights:",
            *[f"- {item}" for item in analysis.applicable_rights[:8]],
            "",
            "Disclaimer: This report is informational and is not legal advice.",
        ]
        lines = []
        for line in raw_lines:
            if not line:
                lines.append("")
                continue
            lines.extend(textwrap.wrap(str(line), width=88) or [""])
        lines = lines[:62]
        stream = "BT /F1 9 Tf 50 800 Td 11 TL " + " T* ".join(f"({self._pdf_escape(line)}) Tj" for line in lines) + " ET"
        stream_bytes = stream.encode("latin-1", errors="replace")
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
            b"<< /Length " + str(len(stream_bytes)).encode("ascii") + b" >>\nstream\n" + stream_bytes + b"\nendstream",
        ]
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for index, obj in enumerate(objects, start=1):
            offsets.append(len(pdf))
            pdf.extend(f"{index} 0 obj\n".encode("ascii"))
            pdf.extend(obj)
            pdf.extend(b"\nendobj\n")
        xref = len(pdf)
        pdf.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode("ascii"))
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.extend(f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
        return bytes(pdf)

    def _pdf_escape(self, value: str) -> str:
        return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").replace("\r", "")
