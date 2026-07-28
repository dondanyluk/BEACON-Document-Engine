# BEACON Document Engine

Code-based document generation platform for Antelope Valley College Information Technology Services.

## Current milestone

**Sprint 1 — Story 3: Layout Engine**

BEACON can now describe document content and position it using a validated, renderer-independent 12-column grid.

## Validate the project

```powershell
py build.py
```

## Run all tests

```powershell
py -m unittest discover -s tests -v
```

## Current architecture

1. Theme Engine
2. Document Model
3. Layout Engine
4. Next: Word Renderer
