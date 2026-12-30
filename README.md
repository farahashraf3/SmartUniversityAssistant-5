# Smart University Assistant
### Hybrid NLP system for university announcement understanding
Galala University–inspired academic workspace · Research prototype · v4.0 discussion edition

A runnable local web application that turns pasted announcements into structured, searchable, date-normalized academic records. This is not an official Galala University system and the initial demo notices are synthetic.

Read [START_HERE.md](START_HERE.md) for Mac setup, live checks and the distinction between earlier metrics and current regression results.

**Start here:** [Release 4 demonstration and evidence](docs/V4_DISCUSSION.md). Run bash START_MAC.command, then bash CHECK_MAC.sh in another terminal. Use bash REPRODUCE.sh for both studies. Main entry point: run.py.

## Quick start (Mac)
Extract the ZIP, open the **SmartUniversityAssistant** folder in VS Code, then open Terminal → New Terminal. For a NEW installation:
```bash
bash setup.sh
bash start.sh
```
For an EXISTING installation, do not delete the working folder or its virtual environment. Stop the server, extract the new ZIP separately, and run `python3 upgrade_existing.py` from the new folder. Enter your old project's full path; the updater preserves the existing SQLite data and virtual environment and makes a backup. Reopen the original folder and run `bash start.sh`. See docs/SIS_GUIDE.md.

## Quick start (Windows)
1. Install 64-bit Python 3.10–3.12, preferably 3.12. Select **Add Python to PATH**.
2. Extract this ZIP to a normal folder; open the extracted `SmartUniversityAssistant` folder.
3. Double-click **SETUP_WINDOWS.bat**. The first installation downloads dependencies and pretrained models (internet required; several GB of disk space for Python packages and model caches).
4. Double-click **START_WINDOWS.bat**. The application opens at http://127.0.0.1:8000. Keep the command window open. No API key is needed.
5. To stop, close the terminal or press Ctrl+C. SQLite keeps the archive between restarts.

macOS/Linux: run `bash setup.sh`, then `bash start.sh`. On Windows, equivalent manual steps:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\activate
python -m pip install "torch>=2.6,<3" --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python setup_models.py
python run.py
```

After setup, models are cached locally. The app uses local inference, not a remote NLP API. To enforce offline mode after the first download, set HF_HUB_OFFLINE=1 before running. Default server binds loopback only; do not expose it publicly without adding authentication, privacy controls, TLS, and production deployment configuration.

## Student course catalog
- AIE241 — Natural Language Processing
- AIE323 — Data Mining
- CSE261 — Computer Network
- CSE251 — Operating System (provisional demo code)
- CSE271 — Web Programming (provisional demo code)
- CSE281 — Image Processing

CSE251 and CSE271 were chosen for this demonstration, not verified as official university course codes. Update them in app/config.py and the sample announcements if necessary. All six courses are available in the archive course filter, and fresh installations contain synthetic examples of each. On upgrade, old synthetic demo samples are replaced without deleting student-created records.

## How to use
- **Student dashboard:** upcoming commitments, grade summaries, announcements, exact conflict alerts and records requiring review.
- **My courses:** six course workspaces with schedule, announcements and marks.
- **My grades:** five editable components totaling 100 (10+30+40+20 combined assignments/quizzes), target calculator, hypothetical final projection, CSV export. Demo marks are synthetic; no official SIS integration.
- **Task & study planner:** manual commitments, priorities, completion, edit/delete, extracted deadline tracking, and separate planning insights.
- **Analyze announcement:** paste an email, website, or LMS text; supply its actual publication/reference date if known. Use the example button for a demo. Analyze, inspect extraction evidence, and save.
- **Announcements:** separate TF-IDF keyword and sentence-embedding semantic search, course and event-type filters, cards, source text, tokens/POS, NER and regex entities, field provenance, edit/delete.
- **Academic schedule:** monthly calendar, day agenda, upcoming deadlines and .ics download.
- **Conflict warnings:** genuine overlapping times or point deadlines within explicit intervals. Date-only commitments are not falsely reported.
- **Model evaluation:** actual saved comparison of rules-only/model-only/hybrid extraction, field metrics, error cases, and LR vs transformer; live classifier comparison.
- Demo dataset appears on first launch. It is labeled synthetic. Delete records to use a clean workspace; if entirely empty, reload demos from Announcements. Alternatively set SUA_SEED_DEMO=0 before the first launch.

## Architecture and suggested five-person rehearsal responsibilities

| Person | Code | Main outputs and demonstration |
|---|---|---|
| P1 | app/preprocessing.py, app/storage.py, data/ | Sentence IDs and spans, tokens, stop words, POS; annotated dataset; SQLite CRUD and restart persistence |
| P2 | app/extraction.py, app/evaluate.py | Regex fields, pretrained NER, event linking, provenance, rules/model/hybrid comparison |
| P3 | app/classification.py, app/evaluate.py | TF-IDF + Logistic Regression, pretrained DistilBERT zero-shot comparison, TF-IDF keyword retrieval |
| P4 | app/temporal.py | Temporal resolution, interval comparisons, warnings, RFC 5545 export |
| P5 | app/semantic.py, app/main.py, web/, run.py | all-MiniLM-L6-v2 sentence embeddings, responsive UI, cards, dashboard, search/schedule/export integration |

See `docs/PROPOSAL_TRACEABILITY.md`, `docs/ANNOTATION_GUIDE.md`, `docs/DEMO_SCRIPT.md`, and `docs/PROJECT_REPORT.md`. The original project plan is in `docs/Original_Proposal.pdf`.

## Tests and evaluation
After setup, from the project folder with the venv active:
```bash
python -m unittest discover -s tests -v
python -m app.evaluate
```
The acceptance suite requires the actual pretrained models. Optional browser smoke test: `pip install playwright`, `playwright install chromium`, then `python tests/browser_smoke.py`. It starts an isolated temporary database and captures screenshots in docs/screenshots. The JSON evaluation report is saved at reports/evaluation.json, not hard-coded into the UI. API documentation: http://127.0.0.1:8000/docs.

## Models & data
- spaCy `en_core_web_sm` pretrained POS + NER model (DATE/LOC-GPE-FAC/ORG/PERSON); no fine-tuning.
- scikit-learn TF-IDF word unigram/bigram and Logistic Regression, deterministic training on 90 authored synthetic training examples.
- `typeform/distilbert-base-uncased-mnli` pretrained zero-shot Transformer evaluated on the same single-event held-out samples.
- `sentence-transformers/all-MiniLM-L6-v2` genuine 384-dimensional embeddings with cosine similarity. Keyword and semantic retrieval query the same SQLite archive.
- 20 separately authored, explicitly labeled held-out announcements with 22 event records. The synthetic test set is intentionally small; the team should review labels and collect real, anonymized announcements for credible external validation.
- Evaluation excludes missing values from true positives and uses exact case-folded field match at the event index within each announcement. Model-only ablation cannot extract course codes/name through regex. No real-world effectiveness claims are made.
- Dates are interpreted in local academic timezone Africa/Cairo and numeric dates are day/month/year. Relative weekdays resolve prospectively from the reference date. "Next week" resolves to Monday–Sunday range, not an invented single date. Deadline "Friday midnight" is interpreted as the end of Friday (Saturday 00:00) with note. If time or year is ambiguous, retain the phrase; do not invent. An unknown event duration remains unknown and is treated as a point for overlap checks.
- Multi-event contextual linking is heuristic and may fail on complex or contradictory prose; review provenance and unresolved flags. Dates and links are not guaranteed authoritative. English is the core prototype scope. Arabic/mixed-language support and live email/LMS connectors are extensions, not claimed as implemented.

## Config and structure
```
app/        Python NLP, storage, API, search and temporal modules
web/        browser UI (HTML/CSS/JS; no Node build needed)
data/       explicit synthetic train / held-out annotations + dataset authoring script
reports/    observed evaluation and test output
notebooks/  executable evaluation and pipeline walkthrough
tests/      executable acceptance and optional browser smoke tests
docs/       documentation, original plan, demo and screenshots
```
Environment variables: SUA_DATABASE (SQLite file), SUA_SEED_DEMO (0/1 on initial launch), SUA_INSTITUTION, SUA_TIMEZONE, SUA_PORT. Default SQLite path data/university.sqlite3. Keep your database backed up separately; ZIP excludes runtime databases and large model caches. The spaCy wheel is bundled for Mac setup. Hugging Face model download is handled by setup_models.py.

## Final discussion / reproducible evidence
The original 20-notice benchmark is a development benchmark: it was visible during prototyping. Use the additional frozen challenge for a new test without post-test tuning.

From a fresh copy, install once (`bash setup.sh` on macOS), then:
```bash
bash start.sh
```
Open http://127.0.0.1:8000 → Analyze announcement. Set publication/reference date **8 February 2027** and paste:
```text
For AIE241, the invigilated written exam begins on 16 February 2027 at 9:30 am in Hall 7.
```
Expected event: Exam; course code AIE241; date 2027-02-16; time 09:30; Hall 7; no deadline. Course name was not explicitly mentioned (catalog can display its name). Click Analyze, View details to inspect source spans, tokens and POS, then optionally save. These values were produced by the actual pipeline on the frozen challenge (fresh-01).

All data are included as permitted authored synthetic examples: `data/train.json` (90 utterances, 15/class), `data/heldout.json` (20 development notices), `data/discussion_holdout.json` (20 frozen challenge notices, 22 events; 18 single-event classification contexts). No real university announcements or personal grades are included. `data/discussion_freeze.json` records pre-inference data/training and production-code hashes. To reproduce the independent-from-tuning run (still synthetic, AI-assisted, not independently human-adjudicated):
```bash
.venv/bin/python -m app.discussion_evidence
```
This verifies hashes, checks normalized exact and char n-gram similarity duplicates across sets, runs majority/LR unigram/LR unigram+bigram and rules/model/hybrid on the same gold cases, and saves `reports/discussion_evidence.json` including actual errors, features and expected/actual outputs. Model configurations are in app/config.py and app/classification.py. Model-only extraction here uses real spaCy and trained LR, not the separate zero-shot transformer comparator used in the earlier benchmark.

## Reuse and AI assistance
The project uses Python, FastAPI, SQLite, scikit-learn, spaCy's en_core_web_sm, the Typeform DistilBERT MNLI model and the all-MiniLM-L6-v2 sentence embedding model. Dependencies and model identifiers are listed above and in requirements.txt. See docs/PROJECT_REPORT.md for experiments and references. ChatGPT substantially assisted drafting and implementation of the code, interface, synthetic examples/gold annotations, tests, troubleshooting and documentation, including the report and presentation. Executed evaluation results are from actual runs; synthetic data are not independently student-adjudicated or real university records. Students must review the code/data, verify their own contributions and rehearse live before submission.
- spaCy: https://spacy.io/models/en
- scikit-learn: https://scikit-learn.org/stable/
- DistilBERT: https://huggingface.co/typeform/distilbert-base-uncased-mnli
- MiniLM: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- iCalendar: https://www.rfc-editor.org/rfc/rfc5545.html

## GitHub and final submission
Commit application source, data, notebooks, tests, model setup instructions and documentation. The notebook `notebooks/Final_Discussion_Evidence.ipynb` reproduces and inspects the frozen challenge. Optional: `.venv/bin/python -m pip install jupyterlab ipykernel`, then `.venv/bin/python -m jupyterlab` and select the project environment. It can also be opened in VS Code using its Jupyter extension. Do not upload local .venv, local SQLite databases, cached model weights, personal marks, IDs or restricted course material. The lecturer requires a **public repository URL**; verify access signed out and ask a teammate to run the README from a fresh clone. Submit report PDF, PowerPoint file and public URL on Canvas before your scheduled discussion. See docs/FINAL_DISCUSSION.md for the checklist and viva rehearsal.

### Discussion-ready interface update
Start with `python run.py` (or the platform launcher). For manual Uvicorn use `python -m uvicorn app.discussion_app:app --host 127.0.0.1 --port 8000`. The Analyze page shows actual token/POS and TF-IDF evidence; Model evaluation includes the frozen challenge, leakage checks, controlled comparison and errors. The frozen model files and test data remain unchanged. The live whole-text trace is illustrative; event-level classification operates on linked event context. Before pressing Analyze, write down expected event fields separately, then compare with the actual cards. Use a new instructor-provided example and a second difficult example.

Reproduce frozen evidence: `python -m app.discussion_evidence`. Run `python -m unittest discover -s tests -v`. Release 4 passed 28 tests including both pretrained model checks in a Linux verification environment. Install the full requirements and run `python setup_models.py` online, then rerun tests offline before the discussion. The previous evaluation and current frozen evidence refer to different snapshots/test sets. Do not tune on the frozen challenge. Data are synthetic; students must verify their own contributions and disclose AI assistance, including this interface update. Publish the repository and have a teammate test a fresh clone; neither action is verified here.
