# Online documents: archived copies

These three documents were first written as online documents. On 12 November 2026 each was exported in full into this folder, so that the repository holds everything and nothing depends on an online service staying available.

| Page | What it is | Online original |
| --- | --- | --- |
| `brd-and-prd-complete-lifecycle.md` | The combined BRD and PRD, sections 1 to 49 | https://claude.ai/artifact/52ejLbxoumMMzKJqwK8npe |
| `architecture-and-technical-design.md` | The system architecture and technical design review | https://claude.ai/artifact/RVQe3HDqnsRpoKBvnd79m5 |
| `early-prd-draft.md` | The first PRD draft, superseded by the combined document | https://claude.ai/artifact/7x4Zf6Z14fq8uvtxecWYVQ |

## Which copy is the master

The repository is the master (ADR-0001). The requirement tables, specs and decisions that these documents contain were split into the numbered folders of `docs/` earlier (`01-product`, `02-business`, `03-engineering` and so on), and those files are the ones to edit and the ones the gstack team reads. These exports are archived mirrors:

- They are read-only. Do not edit them to change a requirement. Edit the master file, then add a line to `CHANGELOG.md`.
- A comparison on the day of export found no requirement ID in the exports that is missing from the master files. The only text that exists in an export and nowhere else is the closing summary (section 49 of the BRD and PRD, the addendum of the architecture review), which only summarises master files.
- Comments made on the online documents are not part of an export. If you rely on any, copy them into a discussion record in `09-discussions/`.

## What the export changed

- Four diagrams that were embedded in the online BRD and PRD (product map, module priorities, society lifecycle, delivery roadmap) cannot be exported as markdown. Their source is kept in `diagrams/source/` and rendered to `diagrams/*.svg`, and the exported page shows them in place. To re-render: `npm install --prefix tools/docs-site` then `npm run --prefix tools/docs-site diagrams`.
- Date and mention chips became plain text.

## Refreshing an export

Only needed if someone edits an online document again. Ask Claude to "re-export the online documents into docs/10-online-documents", or use each document's own Export menu (Markdown) and replace the page, keeping the archive banner at the top. Then run the docs build (`tools/docs-site/README.md`).
