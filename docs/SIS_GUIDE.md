# Student workspace • SIS edition v2.0

The NLP research prototype remains the core of the system. The SIS-inspired interface is a personal academic workspace, not an authenticated or connected university SIS.

## Gradebook
Each course totals 100 points: Midterm 10, Project 30, Final 40, Assignments + Quizzes 20 (default 10 each; editable allocation). No grade is assumed until recorded. A zero is a real grade; a blank is ungraded. Earned points, graded maximum, remaining points, best achievable total and target feasibility are calculated from the components. For example, 9/10 + 27/30 + 7/8 + 8/12 earns 51/60 graded points (85%); 40 final points remain, and reaching 85/100 requires 34/40. CSV exports all courses including whether a grade is synthetic demo or personal. A what-if slider never changes saved grades. Demo values are labeled and can be replaced or cleared.

## My courses
Six independent course workspaces display source announcements, upcoming schedule and grade breakdown. Operating System CSE251 and Web Programming CSE271 are provisional demonstration identifiers, per student direction.

## Planner & conflict center
Add personal study sessions, assessments and deadlines, with course, location, date, exact time, priority and completion. NLP deadlines can be marked complete directly, without modifying source text. Completion removes the item from active planning, the confirmed overlap detector, and calendar export. The archive remains intact. Reviewed alerts remain inspectable.

| Commitment A | Commitment B | Confirmed clash? |
|---|---|---|
| Jan 1 10:00–12:00 | Jan 1 11:30–13:00 | Yes: 30-minute overlap |
| Jan 1 10:00–12:00 | Jan 1 12:00–13:00 | No: adjacent intervals |
| Jan 1 10:00–12:00 | Jan 2 10:00–12:00 | No: different dates |
| Jan 1 10:00–12:00 | Jan 1 11:00 deadline | Yes: deadline falls during event |
| Jan 1 11:00 deadline | Jan 1 11:00 deadline | Yes: simultaneous due times |
| Jan 1 10:00 | Jan 1 date only | No: time unknown |

Confirmed overlaps are separate from non-conflict planning insights (busy days, same-day deadlines, tight transitions, possible duplicate notices, missing times). Start-only events are points; no duration is invented. Exact repeated source text with matching extracted event details is treated as a possible duplicate and reviewed separately. Distinct personal commitments still clash when their times overlap. Actual overlaps require dates and times, not just a shared date.

## Existing Mac installation
Stop your old server (Control+C). Extract the new ZIP to a separate folder. Open the NEW folder in VS Code's terminal and run `python3 upgrade_existing.py` then enter the full path to your OLD project. Confirm only after checking the path. A backup is made of overwritten files/default SQLite DB. Your old virtual environment and existing database are kept. Then open the OLD project in VS Code and run `bash start.sh`. The application migrates only synthetic demo records on first startup; student-created announcements survive. Fresh install: `bash setup.sh` then `bash start.sh`. The spaCy model wheel is bundled because some Mac downloads from GitHub returned an invalid empty wheel. The initial Hugging Face downloads still need internet.
