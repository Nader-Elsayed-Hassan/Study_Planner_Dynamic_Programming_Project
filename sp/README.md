# Student Study Planner

A simple desktop app to organize subjects, tasks, study sessions and a calendar.
Written for the **Dynamic Programming Languages** course: Python, `tkinter` and `sqlite3` only.
No packages to install, no login, no internet.

## Run it (Windows)

    python main.py

Needs Python 3.10 or newer (tkinter comes with the normal Windows installer).
Your data is saved in `study_planner.db` next to `main.py`. Delete that file to reset everything.

Run the tests:

    python -m unittest

## What the app does

| Page | What you can do |
|---|---|
| Dashboard | numbers (subjects, pending, completed, studied today), today's tasks, progress bar, study time |
| Subjects | add / edit / delete subjects, pick a color for each |
| Tasks | add / edit / delete tasks (title, subject, due date, priority), mark done, filter All / Pending / Completed |
| Study Sessions | start / stop a timer, sessions are saved with the subject and duration |
| Calendar | month view, tasks appear on their due date in the subject color |

## Project structure

    main.py                      window, sidebar, switching between pages
    core/database.py             SQLite tables + query() / scalar() / execute()
    core/theme.py                colors, fonts, ttk style (change the look here)
    core/widgets.py              Page base class, Table, show_errors decorator, time formatting
    features/dashboard.py
    features/subjects.py
    features/tasks.py
    features/study_sessions.py
    features/calendar_view.py
    tests/test_database.py       unittest for the database layer

How it works: every page is ONE class in ONE file that inherits from `Page` and has a
`refresh()` method. The sidebar calls `refresh()` each time you open a page. Pages talk to
the database directly with `db.query("SELECT ...")` and `db.execute("INSERT ...")`.
Add and Edit use the same form at the top of the page (`editing_id` tells which one).

## Course concepts used (and where to find them)

Every place is also tagged in the code with a comment like `# Lab 5: closure`.

| Concept | Where |
|---|---|
| Dispatch table (Lab 5) | `PAGES` in `main.py` builds the sidebar; `FILTER_SQL` in `features/tasks.py` picks the SQL |
| Callbacks (Lab 5) | every `command=` on a button, `after(500, self.tick)` in the timer |
| Closures (Lab 5) | `lambda n=name: self.show(n)` in `main.py`; `lambda c=color: ...` in `features/subjects.py`; month buttons in `features/calendar_view.py` |
| Decorator + `functools.wraps` (Lab 5) | `show_errors` in `core/widgets.py`, used on `save`, `delete`, `toggle`, `stop_timer` |
| Inheritance + overriding (Lab 6) | `Page` in `core/widgets.py`; each page overrides `refresh()` |
| Duck typing / Protocol (Lab 6) | `Refreshable` in `core/widgets.py`; `main.py` only needs `refresh()` on a page |
| Runtime errors handled (Ch1/Ch2) | `show_errors`; `sqlite3.IntegrityError` in subjects; `ValueError` for bad dates in tasks |
| Type hints (Ch3) | function signatures in `core/` and `features/` |
| Unit tests | `tests/test_database.py` |

Not used on purpose: metaprogramming (Lab 7) and the interpreter (Labs 8-9). The app does not need them.
If your demonstrator wants them in the project, ask before adding (see the note below).

## Small changes you can make yourself

- Colors / fonts: `core/theme.py`
- Subject colors: `SUBJECT_COLORS` in `core/theme.py`
- First day of the week: `FIRST_WEEKDAY` in `features/calendar_view.py`
- New page: create a class that inherits `Page` with a `refresh()`, then add it to `PAGES` in `main.py`

## Before you submit

The course kit says the official project requirements (topic, team size, deadline, grading) are
NOT in any course file. Confirm with the demonstrator that a study planner is accepted, and that
you can explain each concept in the table above.

---

# If your Claude account runs out of tokens (switching accounts)

Your project lives in this folder, not in the chat, so nothing is lost.
A new account does NOT remember the old chat, so give it the files plus the prompt below.

1. **Back up the folder.** Zip the whole project folder (keep `study_planner.db` only if you want your data).
2. **Open a new chat** on the other account (or wait for the limit to reset on the same one).
3. **Upload the zip.** If space is short, upload only `README.md` and the files you want changed.
   If you have the course repo, upload `AI_COURSE_KIT/README.md` too.
4. **Paste the prompt below** as your first message, then say what you want next.
5. Ask for **one change at a time**, run the app after each one, and send the exact error text if it breaks.

### Prompt to paste into the new chat

```
I'm continuing a project: "Student Study Planner", a Windows desktop app for my university
course "Dynamic Programming Languages". It is written in Python with tkinter and sqlite3 only.
I attached the project. Read README.md and the code first, then wait for my request.

Rules:
- Keep it simple and at student level: readable code, no complicated architecture.
- Standard library only (tkinter, sqlite3). Do not add third-party packages.
- No authentication, backend/API, cloud, social or AI features.
- Keep the structure: main.py, core/ (database, theme, widgets), features/ (one file per page).
- Keep the course concepts visible and tagged in comments (for example "# Lab 5: closure")
  and update the concept table in README.md if you add one.
- Don't change files that aren't related to my request, and don't invent course requirements:
  if something is unclear, ask me.
- When you change code, give me the full updated file(s) and say in a few lines what changed.
- It must run on Windows with: python main.py

Current status: all 5 pages are built (Dashboard, Subjects, Tasks, Study Sessions, Calendar).
Add and edit use a form at the top of the page. Data is saved in study_planner.db.

My request now: <write what you want here>
```

Update the "Current status" lines when you add features, so the next chat starts with the right picture.
