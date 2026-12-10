import unittest
from io import BytesIO
from unittest.mock import patch

from PyPDF2 import PdfReader

from backend.services import pdf_export


class PDFExportTests(unittest.TestCase):
    def test_generates_readable_pdf_when_weasyprint_is_unavailable(self):
        reports = {
            'summary': (
                '<html><head><style>body { color: red; }</style></head>'
                '<body><h1>ATS Summary</h1><p>Overall score: 85</p></body></html>'
            ),
            'skill_report': '<html><body><h2>Skills</h2><li>Python</li></body></html>',
        }

        with patch.object(pdf_export, 'HTML', None):
            pdf_bytes = pdf_export.generate_combined_pdf(reports)

        self.assertTrue(pdf_bytes.startswith(b'%PDF-'))
        pages = PdfReader(BytesIO(pdf_bytes)).pages
        extracted_text = '\n'.join(page.extract_text() or '' for page in pages)
        self.assertIn('Resume Analysis Summary', extracted_text)
        self.assertIn('Overall score: 85', extracted_text)
        self.assertIn('Skills and Action Items', extracted_text)

    def test_rejects_empty_report_data(self):
        with self.assertRaisesRegex(ValueError, 'No report sections'):
            pdf_export.generate_combined_pdf({})


if __name__ == '__main__':
    unittest.main()
