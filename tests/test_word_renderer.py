"""Tests for the BEACON Word renderer."""

import tempfile
import unittest
from pathlib import Path

from docx import Document as OpenWordDocument

from beacon.renderers.word_renderer import WordRenderer
from examples.document_model_demo import build_demo_document


class WordRendererTests(unittest.TestCase):
    """Verify Word output generation."""

    def test_renderer_creates_valid_docx(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "test.docx"
            result = WordRenderer().render(build_demo_document(), output)

            self.assertEqual(result, output)
            self.assertTrue(output.exists())
            self.assertGreater(output.stat().st_size, 10_000)

            rendered = OpenWordDocument(output)
            text = "\n".join(
                [paragraph.text for paragraph in rendered.paragraphs]
                + [
                    cell.text
                    for table in rendered.tables
                    for row in table.rows
                    for cell in row.cells
                ]
            )

            self.assertIn("EMAIL DELEGATION AUTHORIZATION REQUEST", text)
            self.assertIn("ITS-FRM-001", text)
            self.assertIn("REQUESTOR INFORMATION", text)


if __name__ == "__main__":
    unittest.main()
