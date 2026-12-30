**Release 4** — Read docs/V4_DISCUSSION.md first. Earlier results and instructions below are historical where marked.

# Smart University Assistant 4.0 | Mac
Open the extracted SmartUniversityAssistant folder in VS Code. Choose Terminal → New Terminal.

**New Mac installation** — run `bash START_MAC.command`. Prefer Python 3.12. Internet is needed for installation. Open http://127.0.0.1:8000 and keep the terminal open. Later run `bash start.sh`. If the download stops after “Core ready”, run `bash models.sh` online, then restart. Semantic search and zero-shot comparison require downloaded weights. The spaCy English wheel is included.

**Already installed the previous SIS version?** Stop its server, keep both folders separate, and run `python3 upgrade_existing.py` in this new folder. Give the old project folder path. It backs up replaced files and the local database. Reopen the old folder. Run `bash CHECK_MAC.sh` then `bash start.sh`. If a model is missing, run `bash models.sh`. Previously saved announcements retain their earlier extraction. Reanalyze or edit them to apply corrections. A cancellation notice has no active booking. Review and remove the related earlier booking manually.

**Evidence for discussion** — Run `.venv/bin/python -m app.release_check`. The same ten synthetic examples produced 7/10 exact matches before and 10/10 after changes across event label, relevant date, time and location. The cases target known failure patterns. This is a regression check, not a general accuracy estimate. The earlier report, slides, development metrics in the UI and original test logs refer to the previous system. The notebook replays that frozen study using frozen_extraction.py. See reports/release_check.json for this release. The original LR classifier still runs. Explicit wording can override its prediction. Cancelled is a postprocessing status, outside the six learned labels. The system cannot reliably resolve all negations, mixed messages or ambiguous dates.

**GitHub** — Upload the clean source folder before running it, keeping personal files and databases private. Follow docs/FINAL_DISCUSSION.md. ChatGPT assisted the code, data, tests and documentation. The team must review the work and accurately describe its contributions.
