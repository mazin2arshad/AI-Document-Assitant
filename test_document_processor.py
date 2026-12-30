import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf

from document_processor import extract_document_text, extract_docx_text, extract_txt_text


class DocumentTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def write_docx(self, body):
        path = self.folder / "sample.DOCX"
        xml = f"""<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
            <w:body>{body}</w:body></w:document>"""
        with ZipFile(path, "w") as archive:
            archive.writestr("word/document.xml", xml)
        return path

    def test_docx_preserves_order_and_spacing(self):
        path = self.write_docx("""
            <w:p><w:r><w:t>Hel</w:t></w:r><w:r><w:t>lo</w:t>
            <w:tab/><w:t>world</w:t><w:br/><w:t>Next</w:t></w:r></w:p>
            <w:p/>
            <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Cell</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
            <w:p><w:r><w:t>End</w:t></w:r></w:p>""")
        self.assertEqual(extract_document_text(path), "Hello\tworld\nNext\n\nCell\n\nEnd")

    def test_invalid_docx(self):
        path = self.folder / "bad.docx"
        path.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "Could not read DOCX"):
            extract_docx_text(path)
        with ZipFile(path, "w"):
            pass
        with self.assertRaisesRegex(ValueError, "Could not read DOCX"):
            extract_docx_text(path)
        with self.assertRaisesRegex(ValueError, "Could not read DOCX"):
            extract_docx_text(self.write_docx("<w:p>"))

    def test_empty_documents(self):
        txt = self.folder / "empty.txt"
        txt.write_bytes(b" \n")
        for path in (txt, self.write_docx("<w:p/>")):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "No readable"):
                extract_document_text(path)

    def test_txt_unicode(self):
        path = self.folder / "sample.TxT"
        for encoding in ("utf-8", "utf-8-sig"):
            path.write_bytes("Café\r\n\r\n世界\n".encode(encoding))
            self.assertEqual(extract_document_text(str(path)), "Café\n\n世界")

    def test_invalid_encoding(self):
        path = self.folder / "bad.txt"
        path.write_bytes(b"\xff")
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            extract_txt_text(path)

    def test_paths(self):
        for name in ("missing.docx", "missing.txt"):
            with self.assertRaises(FileNotFoundError):
                extract_document_text(self.folder / name)
        path = self.folder / "other.csv"
        path.touch()
        for reader in (extract_document_text, extract_txt_text, extract_docx_text):
            with self.assertRaises(ValueError):
                reader(path)

    def test_pdf_page_numbers(self):
        path = self.folder / "sample.pdf"
        with pymupdf.open() as pdf:
            pdf.new_page().insert_text((72, 72), "First")
            pdf.new_page()
            pdf.new_page().insert_text((72, 72), "Last")
            pdf.save(path)
        self.assertEqual(extract_document_text(path), "[Page 1]\nFirst\n\n[Page 3]\nLast")
