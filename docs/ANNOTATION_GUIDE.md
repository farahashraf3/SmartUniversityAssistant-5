# Annotation guide — Person 1, reviewed by all five

Each training example has an id, text and event label. Each held-out example has id, original text, a reference date, and an ordered event array with gold fields:
course_code, course_name, event_type, event_date_normalized, event_time, location, deadline_normalized, deadline_time. Missing information is JSON null; never infer unknown course names, dates, locations or times.

## Conventions
- Event types: Exam, Assignment, Lecture, Room Change, Registration, General. Choose the main purpose of each distinct event. A preparation submission that clearly belongs to an exam stays in the exam record. If two independent contexts appear, create two records in textual order.
- Course code: preserve code identity, normalize spaces/hyphens. Record the course name only if explicitly present. Do not label currency or room identifiers as course codes.
- Event versus deadline: event date is when the activity occurs; deadline is the last submission or registration time. Reference/publication date is not either.
- Dates are YYYY-MM-DD; time HH:MM, Africa/Cairo. Numeric dates follow day/month/year. Use actual reference date for relative terms. "Next week" denotes a range. Deadline midnight is taken as the end of named day, flagged for review.
- Preserve quoted raw text and annotate source spans when making new annotations. In the app provenance uses character offsets [start,end) and 1-based sentence IDs.
- The gold heldout file was explicitly authored/labeled independently of extraction output, using synthetic examples; it is not human-validated real data. Review all labels as a group, maintain an adjudication log, and add real consented/anonymized examples.
- Maintain train/test separation. Do not use the held-out set to train classification or fine-tune NER. Because the prototype was refined on visible benchmark errors, reserve a new untouched validation set for the final academic claim.
- Suggested team process: each person contributes 10–20 real anonymized or authored examples, two independent reviewers label each held-out record, adjudicate disagreements, then freeze the split.
