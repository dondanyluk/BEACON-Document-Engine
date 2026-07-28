# BEACON Document Engine Architecture

The engine uses three layers:

1. Document model — content and structure.
2. Components and themes — reusable presentation rules.
3. Renderers — Word, PDF, HTML, and future targets.

The document model must not import `python-docx` or contain renderer-specific logic.
