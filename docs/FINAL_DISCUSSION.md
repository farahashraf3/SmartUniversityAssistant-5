**Release 4** — Read docs/V4_DISCUSSION.md first. Earlier results and instructions below are historical where marked.

# AIE241 final discussion readiness checklist

This is the team's preparation guide. The teaching team's PDF and email require 25 marks: 17 shared, 8 individual. Upload all three deliverables to Canvas **before the scheduled discussion**. Actual submission, public GitHub accessibility, individual contribution verification, and live assessment are NOT claimed completed.

## Three submission items
1. Technical report (PDF): problem, data, preprocessing, representation, hybrid method, baseline, frozen challenge results, errors, limitations, sources and AI assistance disclosure.
2. PowerPoint (export the accompanying 10-slide final discussion presentation as .pptx).
3. Public GitHub link: upload the contents of the SmartUniversityAssistant folder; do NOT publish report/IDs, private database, .venv, .env, personal announcements or university-restricted material. Make repository Public, then open link in a signed-out/incognito browser to verify access. A teammate should clone/download and follow README. Submit link on Canvas, not a ZIP instead of the link.

## Teaching-team guide, 34 team checks (0.5 marks each)

| Section | Evidence and readiness |
|---|---|
| Report - 4 checks | Problem/users/output: report section 1. Dataset/method/representation: sections 2-4 and new discussion supplement. Labeled results/limitation: development and frozen challenge separated. Sources & disclosure: report + README. |
| Slides - 2 checks | Pipeline worked example, measured result and conclusion from fixed challenge. Export as PPTX and verify on presentation Mac. |
| GitHub - 4 checks | README, requirements*, setup_models.py, app/config.py, permitted synthetic data, example output, main run.py are present. **Actual public repository URL and fresh teammate clone are pending.** |
| Task/data - 4 checks | fresh-01 raw text and gold output, language/date/negation, balanced class counts, 0 real university examples + 15 training examples/class. |
| Processing/representation - 4 checks | reports/discussion_evidence.json example: original, normalized, actual tokens/POS/spans/filtered lemmas/features and vector shape; rationale and losses. |
| Method/implementation - 6 checks | Pipeline architecture, rule vs NER vs hybrid, stage contract, LR settings, reused components and disclosure, controlled unigram vs unigram+bigram comparison. |
| Evaluation - 6 checks | Frozen challenge data/code hashes; leakage check across training, development, and challenge; exact-field and macro-F1 definitions; transparent TP/FP/FN example; same-case comparison; actual errors retained. No post-run production tuning. |
| Live demonstration - 4 checks | Local runnable system tested in previous release; **teacher inputs and teacher/TA challenging example must be run live; do not preclaim the four checks.** State gold expectation before analyze; compare actual output and where it fails. |

The original 20-notice development benchmark was visible during prototyping and is not an untouched external test. The new 20-notice frozen challenge was authored and labeled before inference and production code hashes were locked. It is still synthetic and AI-assisted, not independently adjudicated or a real held-out university corpus. The experiment deliberately retains errors.

## Live demonstration (practice, not pre-scripted grading)
- Before discussion: setup once, bash start.sh, open http://127.0.0.1:8000. Check model status, availability of offline caches, and database. Go to Analyze announcement.
- Ask teacher for one unfamiliar input. Write predicted course/event/date/time/location/deadline before clicking Analyze. Use true publication date or leave missing. Show tokens, POS and field provenance, compare actual with expected. Save only with permission.
- Ask teacher/TA for a second challenging input. A good rehearsal case: "The library has updated its borrowing policy; there is no submission required." Expect General, no deadline. A known challenge error in fresh-08 is a tutorial predicted Exam. Compare the actual result and explain the likely classifier confusion without hiding it.
- To demonstrate conflicts: create a personal 10:00–12:00 exam and a 11:30–13:00 event on the same date; expect 30 minutes' overlap. Move second to 12:00 or different day; expect no confirmed conflict. This is supplementary to NLP, not a substitute for new raw text.
- Show Model evaluation; note UI old development benchmark. Open reports/discussion_evidence.json for new challenge.
- Optional live script from terminal: python -m app.discussion_evidence, or python -m app.evaluate to rerun development comparison. The frozen script checks the original production hashes; do not change them after test.

## 16 individual checks (8 marks per student)
Each team member must use her own actual contribution and be able to discuss all four categories. The following are prompts, **not claims about who wrote code**. Team members should independently verify a real change, collect a real test output/commit, and state accurately how AI supported them.

| Area | Four questions (each 0.5 marks) |
|---|---|
| Contribution | Which file or experiment did you actually work on? What changed? What issue arose? How did you verify the change? |
| Code and pipeline | Trace a real input line by line. Explain one intermediate token, feature, vector or score. Show how your module connects. Identify the final output. |
| Technical reasoning | Why did you choose this method? What alternative? Predict what changes. Support with measured result or technical reason. |
| Results and errors | Interpret one result. State what it cannot show. Use real error input/output. Propose a test to confirm the explanation. |

Suggested rehearsal ownership, to be agreed and validated by each student:
- P1 preprocessing/data/storage: app/preprocessing.py, app/storage.py; actual tokens, why keep negation/relative date cues, 15 examples/class.
- P2 extraction: app/extraction.py; regex vs NER, cross-sentence linking, exact field micro P/R/F1, fresh-02 deadline misassignment.
- P3 classification: app/classification.py; 692 feature vocabulary on actual observed run, sparse vector, LR C=5, unigrams vs bigrams, 17/18 challenge and fresh-08 confusion.
- P4 temporal/conflict: app/temporal.py, tests/test_sis.py; reference dates, point/interval semantics, exact overlap, unresolved times.
- P5 retrieval/integration: app/semantic.py, app/main.py, web/; TF-IDF vs 384-dimensional embeddings, cosine ranking vs relevance, SIS extension, calendar and browser tests.

## Actual experimental commands
```bash
.venv/bin/python -m app.discussion_evidence
.venv/bin/python -m app.evaluate
.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v
```
Do not replace the frozen challenge with the previous development metrics. When testing new cases, record expected and actual outputs and retain errors. The original benchmark and newer challenge are distinct.
