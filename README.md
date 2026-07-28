# BEACON Document Engine

Code-based document generation platform for Antelope Valley College
Information Technology Services.

## Current milestone

**Sprint 1 - Story 4: Word Renderer v1**

## Install dependencies

```powershell
py -m pip install -r requirements.txt
```

## Build the proof of concept

```powershell
py build.py
```

Generated file:

```text
output/BEACON_Email_Delegation_POC_v0.1.docx
```

## Run all tests

```powershell
py -m unittest discover -s tests -v
```
