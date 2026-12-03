# Peibo Sun · Academic homepage

A responsive, buildless GitHub Pages website with English and Chinese academic CVs.

## Update content

Edit `data/profile.json`, then regenerate the static homepage. The original homepage layout and styling live in `templates/home.html`.

```powershell
python scripts/build_site.py
```

To prepare new CVs for PDF export, install `python-docx` in your Python environment and run:

```powershell
python scripts/build_cv.py
```

The Word drafts go to the system temporary directory under `peibo-academic-cv` (on Windows, `%TEMP%\peibo-academic-cv`). Export them with matching PDF filenames in `resources/`. The website publishes only the two PDFs, with email as the sole contact detail. Check the two-page layout, publication links, and contact block before publishing.

On Windows with Microsoft Word installed, `powershell -File scripts/export_cv.ps1` exports both PDFs automatically in a hidden Word instance.

## Preview

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765`. The original template loads fonts and icons from CDNs and uses a short script to fold sections. The page content and downloads work without JavaScript.

## Publish

This repository retains its existing GitHub Pages structure. Commit and push the reviewed files to the branch configured for GitHub Pages. No hosting migration is required.

See `CONTENT_NOTES.md` for content provenance and fields to verify when updating the CVs.
