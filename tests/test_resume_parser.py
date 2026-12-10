import unittest
from unittest.mock import patch

from backend.services import resume_parser


def _make_text_pdf() -> bytes:
    content = b'BT /F1 18 Tf 20 100 Td (ATS parser test) Tj ET\n'
    objects = [
        b'<< /Type /Catalog /Pages 2 0 R >>',
        b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
        (
            b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 144] '
            b'/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>'
        ),
        b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',
        (
            f'<< /Length {len(content)} >>\nstream\n'.encode('ascii')
            + content
            + b'endstream'
        ),
    ]

    pdf = bytearray(b'%PDF-1.4\n')
    offsets = []
    for index, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f'{index} 0 obj\n'.encode('ascii'))
        pdf.extend(body)
        pdf.extend(b'\nendobj\n')

    xref_offset = len(pdf)
    pdf.extend(f'xref\n0 {len(objects) + 1}\n'.encode('ascii'))
    pdf.extend(b'0000000000 65535 f \n')
    for offset in offsets:
        pdf.extend(f'{offset:010d} 00000 n \n'.encode('ascii'))
    pdf.extend(
        f'trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n'
        f'startxref\n{xref_offset}\n%%EOF\n'.encode('ascii')
    )
    return bytes(pdf)


class ResumeParserTests(unittest.TestCase):
    def test_pdf_upload_extracts_text_without_libmagic(self):
        with patch.object(resume_parser, '_magic', None):
            text, metadata = resume_parser.parse_resume_file(
                _make_text_pdf(),
                'resume.pdf',
            )

        self.assertIn('ATS parser test', text)
        self.assertEqual(metadata['file_type'], 'pdf')

    def test_unknown_file_type_returns_validation_error(self):
        with patch.object(resume_parser, '_magic', None):
            valid, message, file_type = resume_parser.validate_file(
                b'not a supported document',
                'resume.pdf',
            )

        self.assertFalse(valid)
        self.assertIn('Could not identify the file type', message)
        self.assertIsNone(file_type)

    def test_corrupt_pdf_returns_a_friendly_parse_error(self):
        with patch.object(resume_parser, '_magic', None):
            with self.assertRaises(resume_parser.FileParsingError) as error:
                resume_parser.parse_resume_file(b'%PDF-1.4\nbroken', 'resume.pdf')

        self.assertIn('The PDF may be corrupted', str(error.exception))


if __name__ == '__main__':
    unittest.main()
