# Member Tasks - Smart Campus Timetable

This is one shared project. All four members work in the same repository
(`smart-campus-timetable`) and the same file structure. The code is divided
into four equal parts, so every member owns about 25% of the code.

Member 1: @ltariq5499-beep, Member 2: @msubhan3745-pixel, Member 3: @msufwan010-cmyk, Member 4: @villanawan (also in the `CODEOWNERS` file).

## Member 1 - Core and Scheduler (branch: `member1-core`)

About 2,115 lines of Python code.

- `main.py` - app entry point
- `app/main_window.py` - main window and page navigation
- `app/dsa/scheduler.py` - auto-assign engine: teacher, room and
  day/period assignment, clash checks, random free-lecture rule
  (exactly 3 random days with 1 free lecture, other 2 days packed)
- `app/pages/dashboard_page.py` - dashboard page
- `app/theme.py` - app theme and styles
- `app/icons.py` - icons and logo

## Member 2 - Data Structures (branch: `member2-dsa`)

About 2,083 lines of Python code.

- `app/dsa/structures.py` - linked lists, queue (FIFO), stack (LIFO),
  hash table, BST, trie, heap and conflict graph
- `app/dsa/class_ledger.py` - entered-class register built on the DSA rules
- `app/dsa/__init__.py`
- `app/pages/room_change_page.py` - room change queue and undo stack page
- `app/pages/entered_classes_page.py` - entered classes page
- `tests/test_dsa.py` - DSA structure tests

## Member 3 - User Interface (branch: `member3-ui`)

About 2,124 lines of Python code.

- `app/components/badges.py`
- `app/components/cards.py`
- `app/components/numl_header.py`
- `app/components/sidebar.py`
- `app/components/topbar.py`
- `app/pages/class_data_entry_page.py` - class and section data entry
- `app/pages/module_preview_page.py` - teachers, classes and classrooms pages

## Member 4 - Data, Export and Tests (branch: `member4-data`)

About 2,111 lines of Python code.

- `app/data/dummy_data.py` - central data store (starts empty)
- `app/data/fall_2026_data.py` - faculty, classroom and subject catalog data
- `app/timetable_export.py` - download timetable as PDF or CSV
- `app/pages/timetable_page.py` - timetable grid page and download button
- `tests/test_auto_assign.py`
- `tests/test_timetable_scheduler.py`
- `new.py` - launcher alias

Shared files (everyone may edit carefully): `README.md`, `requirements.txt`,
`.gitignore`, `MEMBER_TASKS.md`, `CODEOWNERS`.

## How each member commits their own part

Every member must use their own GitHub account, so the teacher can see who
did how much work.

1. Accept the collaborator invitation (GitHub email or notification).
2. Clone the repository and open it in VS Code:

   ```bash
   git clone https://github.com/<owner>/smart-campus-timetable.git
   cd smart-campus-timetable
   ```

3. Create your own branch:

   ```bash
   git checkout -b member1-core
   ```

   Use your own branch name from the list above.

4. Change only your own files listed above.
5. Commit and push with your own account:

   ```bash
   git add .
   git commit -m "Member 1: core and scheduler"
   git push origin member1-core
   ```

6. On GitHub, open a Pull Request from your branch to `main`.
7. The repository owner reviews and merges every Pull Request.

## Run the app

From the repository root folder:

```bash
pip install PySide6
python main.py
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```
