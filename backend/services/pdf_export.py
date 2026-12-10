import io
import logging
from html.parser import HTMLParser
from xml.sax.saxutils import escape

logger = logging.getLogger('ats_resume_scorer')

try:
    from weasyprint import HTML
except (ImportError, OSError) as exc:
    HTML = None
    WEASYPRINT_IMPORT_ERROR = exc
else:
    WEASYPRINT_IMPORT_ERROR = None


class _ReportTextParser(HTMLParser):
    _BLOCK_STYLES = {
        'h1': 'ReportHeading',
        'h2': 'ReportHeading',
        'h3': 'ReportSubheading',
        'h4': 'ReportSubheading',
        'p': 'ReportBody',
        'li': 'ReportBody',
        'tr': 'ReportBody',
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self._parts = []
        self._style = 'ReportBody'
        self._ignored_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'head', 'script', 'style'}:
            self._ignored_depth += 1
            return
        if self._ignored_depth:
            return
        if tag in self._BLOCK_STYLES:
            self._flush()
            self._style = self._BLOCK_STYLES[tag]
            if tag == 'li':
                self._parts.append('- ')
        elif tag == 'br':
            self._flush()

    def handle_endtag(self, tag):
        if tag in {'head', 'script', 'style'}:
            self._ignored_depth = max(0, self._ignored_depth - 1)
            return
        if not self._ignored_depth and tag in self._BLOCK_STYLES:
            self._flush()

    def handle_data(self, data):
        if not self._ignored_depth:
            self._parts.append(data)

    def _flush(self):
        text = ' '.join(''.join(self._parts).split())
        if text:
            self.blocks.append((self._style, text))
        self._parts.clear()
        self._style = 'ReportBody'

    def parse(self, html):
        self.feed(html)
        self.close()
        self._flush()
        return self.blocks


def _generate_reportlab_pdf(html_docs: dict[str, str]) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

    output = io.BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='ReportTitle',
        parent=styles['Title'],
        alignment=0,
        textColor=colors.HexColor('#3730a3'),
        spaceAfter=16,
    ))
    styles.add(ParagraphStyle(
        name='ReportHeading',
        parent=styles['Heading2'],
        textColor=colors.HexColor('#1e293b'),
        spaceBefore=8,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name='ReportSubheading',
        parent=styles['Heading3'],
        textColor=colors.HexColor('#334155'),
        spaceBefore=6,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name='ReportBody',
        parent=styles['BodyText'],
        leading=14,
        spaceAfter=5,
    ))

    titles = {
        'summary': 'Resume Analysis Summary',
        'skill_report': 'Skills and Action Items',
        'jd_report': 'Quick Actions',
        'recommendations': 'Recommendations',
    }
    story = []
    for index, (name, html) in enumerate(html_docs.items()):
        if index:
            story.append(PageBreak())
        title = titles.get(name, name.replace('_', ' ').title())
        story.append(Paragraph(escape(title), styles['ReportTitle']))

        parser = _ReportTextParser()
        blocks = parser.parse(html)
        if not blocks:
            raise ValueError(f'The {name!r} report contains no readable text.')

        for style_name, text in blocks:
            safe_text = text.encode('cp1252', errors='replace').decode('cp1252')
            story.append(Paragraph(escape(safe_text), styles[style_name]))
            story.append(Spacer(1, 0.06 * inch))

    SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title='ATS Resume Analysis Report',
    ).build(story)
    return output.getvalue()


def generate_combined_pdf(html_docs: dict[str, str]) -> bytes:
    if not html_docs:
        raise ValueError('No report sections were provided for PDF generation.')

    if HTML is not None:
        try:
            documents = [HTML(string=html).render() for html in html_docs.values()]
            first_doc = documents[0]
            for other_doc in documents[1:]:
                first_doc.pages.extend(other_doc.pages)
            return first_doc.write_pdf()
        except Exception as exc:
            logger.warning(
                'WeasyPrint PDF generation failed; using ReportLab fallback: %s',
                exc,
            )
    else:
        logger.warning(
            'WeasyPrint is unavailable; using ReportLab fallback: %s',
            WEASYPRINT_IMPORT_ERROR,
        )

    return _generate_reportlab_pdf(html_docs)
