# Support Rate Working Papers

The technical paper specifies the measurement protocol and its Python
implementation. The governance paper develops its use in organizational
controls, monitoring and oversight. Both include an APA software reference to
the repository and a reference to the companion paper.

| Paper | Editable source | Word | PDF |
|---|---|---|---|
| Measurement methods and technical implementation | [Markdown](support-rate-implementation.md) | [Word](rendered/support-rate-implementation.docx) | [PDF](rendered/support-rate-implementation.pdf) |
| Governance and decision support | [Markdown](support-rate-governance.md) | [Word](rendered/support-rate-governance.docx) | [PDF](rendered/support-rate-governance.pdf) |

The Markdown files are the editable manuscript sources. Word editions use
editable equations, APA tables and hanging-indent references. The
[build manifest](rendered/build-manifest.json) identifies the exact manuscript
commit and records SHA-256 hashes for the sources, Word files and PDFs.

## Rebuild the editions

Document tools are separate from the scoring library. They require Pandoc
(the recorded build used 3.6.2) and the build-only Python packages in
`tools/requirements-papers.txt`. Create a separate environment from the
repository root:

```sh
python3.12 -m venv .venv-papers
.venv-papers/bin/python -m pip install -r tools/requirements-papers.txt
.venv-papers/bin/python tools/build_papers.py --source-commit <manuscript-commit>
.venv-papers/bin/python tools/check_papers.py
```

Use the full commit containing the manuscript versions actually being built;
the builder records that supplied identity and hashes the local input files.
It does not verify that uncommitted inputs match the supplied commit. On
Windows, use `py -3.12` to create the environment and
`.venv-papers\Scripts\python.exe` for subsequent commands.

The included PDF exporter uses Microsoft Word's native AppleScript interface
on macOS. It opens only the named generated paper files, exports PDFs, and
renders each page to a local QA directory. Word may request permission for
the output folder. Close any previously opened generated paper before
rebuilding its Word file. Other open documents are left unchanged.

```sh
.venv-papers/bin/python tools/render_papers.py --qa-directory /path/to/paper-qa
```

Microsoft Word's export on another operating system can also produce PDFs;
the included export script itself is macOS-specific. The scorer has no Word,
Pandoc or document-package dependency. Inspect every rendered page after
export, checking equations, table continuations, code blocks and reference
links. Structural checks complement page review.
