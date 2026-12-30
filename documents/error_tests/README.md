# Document processor error tests
Extract this folder into your project. Run main.py separately for each test and enter the corresponding path.

| Input | Expected behaviour |
| --- | --- |
| error_tests/missing_file.pdf (intentionally NOT included) | File not found |
| error_tests/unsupported.csv | Unsupported file type |
| error_tests/empty.txt | No readable text |
| error_tests/whitespace_only.txt | No readable text |
| error_tests/empty.docx | No readable text |
| error_tests/corrupted.docx | Could not read Word document |
| error_tests/corrupted.pdf | Could not read PDF |
| error_tests/invalid_utf8.txt | Clear encoding error if UTF-8-only, or successful decoding under an intentional fallback policy |

The corrupt samples are intentionally malformed, not unsafe executable content. Empty DOCX is a real, structurally valid Word file with no text. User-facing error wording can differ. Expected outcomes depend on your implementation; the goal is no unhandled traceback on invalid input.
