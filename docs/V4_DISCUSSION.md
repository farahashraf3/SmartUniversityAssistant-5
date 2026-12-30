# AIE241 | Discussion walkthrough for release 4

## Before the demonstration
Open the extracted folder in VS Code on the Mac. Install with bash START_MAC.command while online. After a full installation run bash CHECK_MAC.sh and expect 28 passing tests. Run bash REPRODUCE.sh to regenerate the study files. Start the web application with bash start.sh. These launchers use the project environment. If either external model is missing, reconnect and run bash models.sh before restarting. The English spaCy wheel is included. The other two weights download at setup. A separate Linux environment passed the 28 tests and the Chromium workflow. Check your presentation Mac separately.

## Live demonstration (guide pp. 3–4)
1. Open Analyze announcement. For rehearsal enter “AIE323 midterm starts at noon on 11 May 2027 in Room 31.” without the quotation marks. Set 3 May 2027 as reference. Select Exam and write down AIE323, 11 May 2027, 12:00, Room 31, no deadline. Ask the instructor for two new texts in the actual demonstration, including a challenging one. State your expectation before each run.
2. Run Analyze. Compare label, date, time, venue and deadline separately. The automatic match indicator checks only the first label. Inspect highlighted regex spans and the detail drawer for POS and provenance. Follow app/pipeline.py → app/extraction.py → app/temporal.py. Show the actual feature weights in the trace. TF-IDF retains local patterns and downweights common terms. Long-distance dependencies are lost. Stop-word filtering is displayed separately. The classifier fits on raw training texts to retain cues like “not”.
3. The rehearsal LR prediction was Lecture. The explicit midterm cue corrected it to Exam. Try removing “midterm” with all other words fixed. Compare predictions and feature weights to test whether scheduling vocabulary outweighs the assessment cue. Never count amended examples as unseen data. For a multi-event text, the whole-input trace can differ from each linked segment.
4. Save only permissioned examples. Verify keyword and semantic search, calendar export and overlapping intervals. A 10:00–12:00 exam and 11:30–13:00 session overlap by 30 minutes on the same date. Move the second start to 12:00 and check again. Review earlier bookings manually after a cancellation.

## Which experiment to explain
The report from the earlier release describes the original development set and frozen 20-notice study. Their results remain available separately. The 10 regression cases target known problems. The current audit uses 18 additional synthetic, AI-assisted, single-event notices, fixed before inference. The gold labels have no independent human adjudication. Only 3 examples represent each class. One miss changes recall by 33.3 percentage points for that class. No real campus records were tested. See data/audit.json, data/audit_lock.json and reports/audit*.json. Exact normalized and character 3–5 gram TF-IDF cosine checks at 0.80 returned zero duplicates across the checked splits. Shared phrasing or author bias can remain.

| Classifier | Correct | Macro F1 |
|---|---:|---:|
| Majority (alphabetical tie break) | 3/18 | 4.76% |
| Unigram LR | 16/18 | 89.17% |
| Unigram + bigram LR | 16/18 | 88.73% |
| Zero-shot DistilBERT MNLI | 8/18 | 39.44% |

Only n-gram range varies between the LR runs. Training, references, class weights, C=5, max_iter=1000 and scoring remain fixed. Increasing C weakens regularization and may overfit these 90 examples. Bigrams add adjacent-word patterns and sparse features. Accuracy tied while per-class errors differed. Macro F1 averages class F1 equally. The confusion matrix uses gold rows and LR prediction columns. The second LR miss was a tutorial predicted as Registration. Both errors concern event labels in scheduled notices. Test paired word substitutions on fresh examples.

Extraction scores exact indexed field values after case folding and trimming. Missing values earn no true positives. Rules alone yielded 59 TP, 1 FP and 1 FN, so micro F1 = 118 / 120 = 98.33%. Model-only F1 was 68.09%. Hybrid scored 60/60 reference fields with no extra values. This small sample does not establish reliable performance on real notices, negation, cancellations or multiple events. Use the older frozen challenge for multi-event errors. Show the original text and actual output when discussing a failure.

## Individual work and submission (guide pp. 2 and 5)
Use docs/FINAL_DISCUSSION.md for the 34 shared and 16 individual checks. Each person should open her own work, show the change and verification, trace a value, explain a design tradeoff and interpret an error. Record only actual contributions. ChatGPT assisted implementation, synthetic annotation, testing and documentation. Cite the reused packages and models in README. Keep credentials, personal grades and IDs out of GitHub. Verify a public link signed out and ask another team member to follow README from a clean clone. Submit the report, exported PowerPoint and public URL on Canvas before the discussion.
