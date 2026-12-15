# NUML Smart Campus Management System

## UI Preview

![Smart Campus UI Preview](preview.png)


PySide6 desktop app for NUML University Faisalabad (Fall 2026), built on
custom DSA structures (linked lists, queue, stack, hash table, BST, trie,
heap, conflict graph).

## Empty start (important)

The app starts empty on purpose:

- No sections are preloaded and no timetable is generated at startup.
- All 32 classrooms show **Available**; none is assigned/occupied.
- Enter sections yourself in **Class Data Entry** — only then do they
  show in Entered Classes / Classes & Sections.
- Rooms become **Occupied** only after the timetable is generated from
  your entered sections.
- Faculty (64) and classroom (32) lists are catalog/reference data for
  the entry form.

## Run

From the repository root folder:

```bash
pip install PySide6
python main.py
```

(Run `main.py`, not `app/main_window.py`.)

## Tests

```bash
python -m unittest discover -s tests -v
```

## Auto-assign classes & timetable (v4)

1. Enter a section in **Class Data Entry** and save it. Classes are
   assigned automatically (teacher + room + day/period).
2. Or press **Auto-Assign Classes & Generate Timetable** on the
   **Timetable** page.
3. The timetable looks like the printed timetable: **Monday-Friday rows,
   Period 1-9 columns** (8:30-9:20 to 3:50-4:40). Each cell shows
   **Room, Subject, Teacher**; an empty cell is **Free**. A lab is one
   long block of 3 periods.
4. **Free lecture rule:** on every generation, exactly **3 days are
   chosen at random** for each section, and each of those 3 days has
   exactly **1 free lecture** between classes. The other 2 days have no
   reserved free period and are packed as full/compact as possible.
   If a class cannot fit clash-free, the app reports it instead of
   silently dropping it.
5. **Download:** after generating, press **Download Timetable**. Choose
   PDF or CSV and the folder (the dialog starts in Downloads). The file
   is saved on this computer and the app shows the saved path.
6. Assignment is clash-free: at one time, one section, one teacher and
   one room have only one class. Room capacity is never below section
   strength, and labs go to lab rooms.

## Group collaboration (4 members)

The code is divided into four equal parts inside this one project.
See `MEMBER_TASKS.md` for each member's files, branch name and the
exact commit and Pull Request steps. `CODEOWNERS` maps every file to
its member; replace the placeholder usernames with real GitHub usernames.
