"""Fall 2026 Campus Dataset for NUML University Faisalabad.

Contains:
1. Exact 32 Classrooms & Strengths specified by the user:
   - Old DLD: 1 class (strength 50)
   - English Dept: 8 classes (strength 45)
   - MS Dept: 7 classes (strength 40)
   - CS Dept: classes 1-4 (strength 70), classes 5-16 (strength 40)
2. Exact 64 Faculty members (9 Doctors, 24 Male Lecturers, 31 Female Lecturers)
   from the Fall 2026 Faculty & Semester-wise Course Allocation PDF.
3. Exact 38 Semester Sections across 4 Programs:
   - BSCS (Semesters 1 to 8: 11 sections)
   - BSAI (Semesters 1 to 8: 9 sections)
   - BSSE (Semesters 1 to 8: 10 sections)
   - BSIT (Semesters 1 to 8: 8 sections)
4. Normalized Course-to-Instructor index (Theory & Lab) for clash-free scheduling.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class RoomSpec:
    code: str
    building: str
    capacity: int
    room_type: str


@dataclass(frozen=True)
class FacultySpec:
    emp_id: int
    name: str
    category: str  # "Doctor", "Male Lecturer", "Female Lecturer"
    department: str
    courses: tuple[str, ...]


@dataclass(frozen=True)
class SectionSpec:
    code: str
    program: str
    department: str
    semester: int
    strength: int
    shift: str
    subjects: tuple[str, ...]


def build_classrooms_spec() -> list[RoomSpec]:
    """Build the exact 32 classrooms requested by the user."""
    rooms: list[RoomSpec] = [
        RoomSpec("Old-DLD", "Old DLD", 50, "DLD / Lecture Hall"),
    ]
    for i in range(1, 9):
        rooms.append(RoomSpec(f"ENG-{i}", "English Dept", 45, "Lecture Hall"))
    for i in range(1, 8):
        rooms.append(RoomSpec(f"MS-{i}", "MS Dept", 40, "Lecture Hall"))
    for i in range(1, 5):
        rooms.append(RoomSpec(f"CS-{i}", "CS Dept", 70, "Large Lecture Hall"))
    for i in range(5, 17):
        rooms.append(RoomSpec(f"CS-{i}", "CS Dept", 40, "CS Classroom / Lab"))
    return rooms


CLASSROOMS_SPEC: list[RoomSpec] = build_classrooms_spec()


FACULTY_DATA: list[FacultySpec] = [
    # Doctors (Dr.) - 9
    FacultySpec(1, "Dr. Aqsa Nazir", "Doctor", "Mathematics", ("Pre Math-I", "Pre Math-II", "Calculus & Analytical Geometry", "Probability & Statistics")),
    FacultySpec(2, "Dr. Muhammad Nawaz", "Doctor", "Humanities", ("Pakistan Studies", "Ideology and Constitution of Pakistan")),
    FacultySpec(3, "Dr. Tahira Ahmed", "Doctor", "Applied Physics", ("Applied Physics", "Applied Physics Lab / App. Physics/DLD Lab", "Calculus")),
    FacultySpec(4, "Dr. Muhammad Arslan Rauf", "Doctor", "Computer Science", ("Pakistan Studies", "AICT-T", "Computer Networks-T")),
    FacultySpec(5, "Dr. Innayat Ullah", "Doctor", "Islamic Studies", ("Fehm-e-Quran (FQ I / FQ II / Holy Quran)",)),
    FacultySpec(6, "Dr. Muhammad Abdul Basit", "Doctor", "Mathematics", ("Discrete Structures", "Multivariable Calculus")),
    FacultySpec(7, "Dr. Rabia", "Doctor", "Mathematics", ("Calculus & Analytical Geometry", "Linear Algebra")),
    FacultySpec(8, "Dr. Muhammad Pervez Akhtar", "Doctor", "Computer Science", ("Analysis of Algorithm",)),
    FacultySpec(9, "Dr. Naeem Raza", "Doctor", "Information Technology", ("Internet of Things (IoT)", "Fundamentals of DevOps")),

    # Male Lecturers (Mr.) - 24
    FacultySpec(10, "Mr. Muhammad Sami Aqeel", "Male Lecturer", "Computer Science", ("PF-T (Programming Fundamentals - Theory)", "PF-Lab", "Automata Theory")),
    FacultySpec(11, "Mr. Kaleem Abbas", "Male Lecturer", "Islamic Studies", ("Islamic Studies",)),
    FacultySpec(12, "Mr. Hamid Nawaz", "Male Lecturer", "Computer Science", ("OOP-T (Object-Oriented Programming - Theory)", "OOP-Lab", "Operating System", "Professional Practices")),
    FacultySpec(13, "Mr. Rao Umer Farooq", "Male Lecturer", "Information Technology", ("Discrete Structures", "Digital Marketing", "Information Security", "Information Security Lab")),
    FacultySpec(14, "Mr. Aized Amin Soofi", "Male Lecturer", "Computer Science", ("Data Structures - T",)),
    FacultySpec(15, "Mr. Awais Shaukat", "Male Lecturer", "Artificial Intelligence", ("DLD-T (Digital Logic Design - Theory)", "DLD-Lab", "Artificial Intelligence-T", "COAL-T")),
    FacultySpec(16, "Mr. Muhammad Azeem", "Male Lecturer", "Computer Science", ("Database Systems-T", "Web Technology", "Digital Marketing")),
    FacultySpec(17, "Mr. Syead Ali Hamza", "Male Lecturer", "Computer Science", ("Data Structures-Lab", "Web Technology-Lab", "Web Engineering-Lab")),
    FacultySpec(18, "Mr. Naveed Anjum", "Male Lecturer", "Software Engineering", ("Professional Practices", "SW Testing & QA-T", "Analysis of Algorithm")),
    FacultySpec(19, "Mr. Zubair Afzal", "Male Lecturer", "Computer Science", ("Advanced Programming (VP)", "Advanced Programming (VP)-Lab", "Mobile Application Development", "KR & R-T")),
    FacultySpec(20, "Mr. Usman Rasheed", "Male Lecturer", "Computer Science", ("COAL-T", "Analysis of Algorithm", "Computer Organization & Assembly Language", "IoT")),
    FacultySpec(21, "Mr. Salman Shahid", "Male Lecturer", "Computer Science", ("Data Structures-Lab", "Database Systems-Lab", "FYP Lab", "KR & R Lab")),
    FacultySpec(22, "Mr. Hassan Raza", "Male Lecturer", "Management Sciences", ("Economics for Computing",)),
    FacultySpec(23, "Mr. Muhammad Mounas Samim", "Male Lecturer", "Management Sciences", ("Accounting Fundamentals",)),
    FacultySpec(24, "Mr. Subhan Arif", "Male Lecturer", "Software Engineering", ("Software Engineering",)),
    FacultySpec(25, "Mr. Usama Shazore", "Male Lecturer", "Artificial Intelligence", ("Programming Fundamentals-Lab", "Artificial Intelligence", "Artificial Intelligence-Lab", "Visual Programming", "Visual Programming-Lab", "Professional Practices")),
    FacultySpec(26, "Mr. Salman Khizer", "Male Lecturer", "Software Engineering", ("Software Engineering", "Software Design Architecture", "Database Systems")),
    FacultySpec(27, "Mr. Muhammad Umer Ghani", "Male Lecturer", "Software Engineering", ("Software Requirement Engineering", "Software Requirement Engineering-Lab")),
    FacultySpec(28, "Mr. Asad Shakoor", "Male Lecturer", "Information Technology", ("Data Structures", "Data Structures-Lab", "Professional Practices", "Database Administration & Management", "Database Administration & Management-Lab")),
    FacultySpec(29, "Mr. H.M. Adnan Asghar", "Male Lecturer", "Computer Science", ("Data Structures", "Data Structures-Lab", "Programming Fundamentals-Lab")),
    FacultySpec(30, "Mr. Muhammad Umar", "Male Lecturer", "Software Engineering", ("HCI & Computer Graphics", "HCI & Computer Graphics Lab", "Software Quality Engineering", "Software Quality Engineering-Lab")),
    FacultySpec(31, "Mr. Ahsan Aftab", "Male Lecturer", "Software Engineering", ("Web Engineering", "Web Engineering-Lab", "Game Application Development-Lab", "Application Development")),
    FacultySpec(32, "Mr. Ehtisham Hassan", "Male Lecturer", "Software Engineering", ("Mobile Application Development", "Mobile Application Development-Lab", "Software Project Management", "Software Project Management-Lab")),
    FacultySpec(33, "Mr. Muhammad Arshad", "Male Lecturer", "Humanities", ("Chinese Foreign Language",)),

    # Female Lecturers (Ms.) - 31
    FacultySpec(34, "Ms. Zubia Shakeel", "Female Lecturer", "English", ("Functional English",)),
    FacultySpec(35, "Ms. Sehar Elahi", "Female Lecturer", "Computer Science", ("AICT-Lab", "DLD-Lab", "OOP-Lab", "COAL-Lab")),
    FacultySpec(36, "Ms. Ayesha Ayub", "Female Lecturer", "Computer Science", ("AICT-T", "Operating System-T", "Operating System-Lab", "Professional Practices", "Digital Marketing")),
    FacultySpec(37, "Ms. Faiza", "Female Lecturer", "Computer Science", ("AICT-Lab", "Database Systems-Lab", "Operating System-Lab", "P & DC-Lab")),
    FacultySpec(38, "Ms. Mahin Bhatti", "Female Lecturer", "English", ("Expository Writing", "Functional English")),
    FacultySpec(39, "Ms. Fatima Nisar", "Female Lecturer", "Humanities", ("Civics and Comm. Engt.",)),
    FacultySpec(40, "Ms. Sara Naeem", "Female Lecturer", "Computer Science", ("Digital Marketing", "OOP-T", "FQ II", "Professional Practices")),
    FacultySpec(41, "Ms. Tayyeba Shahzadi", "Female Lecturer", "Mathematics", ("Linear Algebra", "Multivariable Calculus", "Intro. to Psychology", "Civics & Community Engagement")),
    FacultySpec(42, "Ms. Kalsoom Fatima", "Female Lecturer", "Computer Science", ("DLD-T", "Software Engineering", "Automata Theory", "Compiler Construction", "Compiler Construction Lab")),
    FacultySpec(43, "Ms. Noor Eman", "Female Lecturer", "Artificial Intelligence", ("Artificial Intelligence LAB", "PF-Lab", "HCI & CG-Lab", "DLD-Lab")),
    FacultySpec(44, "Ms. Misbah Chaudhry", "Female Lecturer", "Mathematics", ("Statistics and Probability",)),
    FacultySpec(45, "Ms. Sajeela Bano", "Female Lecturer", "Computer Science", ("Computer Architecture", "Computer Architecture-Lab")),
    FacultySpec(46, "Ms. Naila Nawaz", "Female Lecturer", "Artificial Intelligence", ("Web Engineering", "P & DC", "PF-T", "ANN & DL-T")),
    FacultySpec(47, "Ms. Bushra Majeed", "Female Lecturer", "Computer Science", ("Advanced DBMS", "Advanced DBMS-Lab", "HCI & CG-T", "Data Structures-T", "Database Systems-T")),
    FacultySpec(48, "Ms. Saira Ishtiaq", "Female Lecturer", "Artificial Intelligence", ("Machine Learning-T", "Machine Learning-Lab", "Programming for AI", "Programming for AI-Lab")),
    FacultySpec(49, "Ms. Aneela Zaheer", "Female Lecturer", "English", ("Technical and Business Writing",)),
    FacultySpec(50, "Ms. Sehrish Maqbool", "Female Lecturer", "Software Engineering", ("Programming Fundamentals", "Professional Practices")),
    FacultySpec(51, "Ms. Rabia Maqbool", "Female Lecturer", "Software Engineering", ("AICT", "Software Const. & Devel.", "Software Const. & Devel. Lab", "Database Systems Lab")),
    FacultySpec(52, "Ms. Wajiha Saleem", "Female Lecturer", "Information Technology", ("AICT-Lab",)),
    FacultySpec(53, "Ms. Maida Zafar", "Female Lecturer", "English", ("Functional English",)),
    FacultySpec(54, "Ms. Naila Batool", "Female Lecturer", "Information Technology", ("Computer Networks", "Computer Networks-Lab", "Web Technologies", "Web Technologies-Lab")),
    FacultySpec(55, "Ms. Nousheen Zafar", "Female Lecturer", "Mathematics", ("Linear Algebra", "Multivariable Calculus")),
    FacultySpec(56, "Ms. Saba Tanveer", "Female Lecturer", "Management Sciences", ("Entrepreneurship",)),
    FacultySpec(57, "Ms. Kainat Amjad", "Female Lecturer", "Software Engineering", ("Digital Logic Design", "Digital Logic Lab", "Analysis of Algorithm", "AICT", "AICT-Lab")),
    FacultySpec(58, "Ms. Sana Saeed", "Female Lecturer", "Information Technology", ("Digital Logic Design", "Digital Logic Lab", "Computer Organization & Assembly Language", "CO&AL-Lab")),
    FacultySpec(59, "Ms. Saba Akram", "Female Lecturer", "Software Engineering", ("Computer Networks", "Computer Networks-Lab", "Software Testing", "Software Testing-Lab")),
    FacultySpec(60, "Ms. Tehmina Tahi", "Female Lecturer", "English", ("Technical & Business Writing",)),
    FacultySpec(61, "Ms. Hina Zafar", "Female Lecturer", "Computer Science", ("Parallel and Distributed Computing (P&DC)", "P&DC-Lab", "Computer Networks")),
    FacultySpec(62, "Ms. Rubeela Alam", "Female Lecturer", "English", ("Expository Writing", "Functional English")),
    FacultySpec(63, "Ms. Aneela Nazir", "Female Lecturer", "Humanities", ("Intro. to Psychology",)),
    FacultySpec(64, "Ms. Ambreen Ramay", "Female Lecturer", "Information Technology", ("System & Network Administration", "System & Network Administration-Lab", "IT Infrastructure", "IT Infrastructure-Lab", "Virtual System Services", "Virtual System Services Lab")),
]


# 38 Semester Sections across BSCS, BSAI, BSSE, BSIT (semesters 1-8)
SECTIONS_DATA: list[SectionSpec] = [
    # BSCS (Computer Science) - Semesters 1 to 8 (11 sections)
    SectionSpec("BSCS-1A", "BSCS", "Computer Science", 1, 45, "Morning", (
        "Functional English", "PF-T", "PF-Lab", "Islamic Studies", "Pakistan Studies",
        "Pre Math-I", "AICT-T", "AICT-Lab", "Applied Physics", "Applied Physics Lab",
    )),
    SectionSpec("BSCS-1B", "BSCS", "Computer Science", 1, 45, "Morning", (
        "Applied Physics", "Applied Physics Lab", "Functional English", "PF-T", "PF-Lab",
        "Islamic Studies", "Pre Math-I", "Pakistan Studies", "AICT-T", "AICT-Lab",
    )),
    SectionSpec("BSCS-2", "BSCS", "Computer Science", 2, 55, "Morning", (
        "Pre Math-II", "Expository Writing", "Discrete Structures", "OOP-Lab", "OOP-T",
        "Ideology and Constitution of Pakistan", "Calculus and Analytical Geometry", "Civics and Comm. Engt.",
    )),
    SectionSpec("BSCS-3A", "BSCS", "Computer Science", 3, 40, "Morning", (
        "Data Structures-T", "Data Structures-Lab", "Digital Marketing", "DLD-T", "DLD-Lab",
        "Database Systems-T", "Database Systems-Lab", "Fehm-e-Quran 1", "Linear Algebra",
    )),
    SectionSpec("BSCS-3B", "BSCS", "Computer Science", 3, 40, "Morning", (
        "Digital Marketing", "Linear Algebra", "Data Structures-T", "Data Structures-Lab",
        "Database Systems-T", "Database Systems-Lab", "Fehm-e-Quran 1", "DLD-T", "DLD-Lab",
    )),
    SectionSpec("BSCS-4", "BSCS", "Computer Science", 4, 52, "Morning", (
        "Professional Practices", "Software Engineering", "Web Technology", "Web Technology-Lab",
        "Advanced Programming (VP)", "Advanced Programming (VP)-Lab", "COAL-Lab", "COAL-T",
        "Artificial Intelligence LAB", "Artificial Intelligence-T",
    )),
    SectionSpec("BSCS-5A", "BSCS", "Computer Science", 5, 40, "Morning", (
        "Multivariable Calculus", "Statistics and Probability", "Automata Theory",
        "Operating System-T", "Operating System-Lab", "Computer Architecture-Lab",
        "Computer Architecture", "Web Engineering-Lab", "Web Engineering",
    )),
    SectionSpec("BSCS-5B", "BSCS", "Computer Science", 5, 40, "Morning", (
        "Web Engineering", "Web Engineering-Lab", "Statistics and Probability",
        "Computer Architecture-Lab", "Computer Architecture", "Operating System-Lab",
        "Operating System-T", "Automata Theory", "Multivariable Calculus",
    )),
    SectionSpec("BSCS-6th", "BSCS", "Computer Science", 6, 44, "Morning", (
        "Mobile Application Development", "Mobile Application Development-Lab",
        "Computer Networks-T", "Computer Networks-Lab", "Advanced DBMS", "Advanced DBMS-Lab",
        "Analysis of Algorithm", "Machine Learning-T", "Machine Learning-Lab",
        "Technical and Business Writing",
    )),
    SectionSpec("BSCS-7th", "BSCS", "Computer Science", 7, 38, "Morning", (
        "P&DC-Lab", "P&DC", "Compiler Construction", "Compiler Construction Lab",
        "HCI & CG-T", "HCI & CG-Lab", "SW Testing & QA-Lab", "SW Testing & QA-T",
    )),
    SectionSpec("BSCS-8th", "BSCS", "Computer Science", 8, 36, "Morning", (
        "Economics for Computing", "Mobile Application Development",
        "Mobile Application Development-Lab", "P&DC",
    )),

    # BSAI (Artificial Intelligence) - Semesters 1 to 8 (9 sections)
    SectionSpec("BSAI-1st", "BSAI", "Artificial Intelligence", 1, 55, "Morning", (
        "Functional English", "AICT-T", "AICT-Lab", "Discrete Structures", "Pre Math-I",
        "Islamic Studies", "PF-T", "PF-Lab", "Applied Physics", "Applied Physics Lab",
    )),
    SectionSpec("BSAI-2", "BSAI", "Artificial Intelligence", 2, 50, "Morning", (
        "Pre Math-II", "Calculus and Analytical Geometry", "DLD-T", "DLD-Lab",
        "OOP-T", "OOP-Lab", "Expository Writing", "Pakistan Studies",
        "Civics and Comm. Engt.", "Fehm-e-Quran 1",
    )),
    SectionSpec("BSAI-3A", "BSAI", "Artificial Intelligence", 3, 40, "Morning", (
        "Data Structures-Lab", "Statistics and Probability", "Multivariable Calculus",
        "Programming for AI", "Programming for AI-Lab", "Digital Marketing",
        "Professional Practices", "FQ II", "Data Structures-T",
    )),
    SectionSpec("BSAI-3B", "BSAI", "Artificial Intelligence", 3, 40, "Morning", (
        "Programming for AI", "Programming for AI-Lab", "Data Structures-T",
        "Data Structures-Lab", "Multivariable Calculus", "Professional Practices",
        "Digital Marketing", "Statistics and Probability", "FQ II",
    )),
    SectionSpec("BSAI-4th", "BSAI", "Artificial Intelligence", 4, 45, "Morning", (
        "Linear Algebra", "Digital Marketing", "Database Systems-Lab", "Database Systems-T",
        "Artificial Intelligence-T", "Artificial Intelligence LAB", "Analysis of Algorithm",
        "Advance Statistics", "Advance Statistics-Lab",
    )),
    SectionSpec("BSAI-5th", "BSAI", "Artificial Intelligence", 5, 42, "Morning", (
        "Accounting Fundamentals", "ANN & DL-T", "ANN & DL-Lab", "Machine Learning-Lab",
        "Machine Learning-T", "FYP Lab", "KR & R-Lab", "KR & R-T",
        "Software Engineering", "COAL-T", "COAL-Lab",
    )),

    SectionSpec("BSAI-6th", "BSAI", "Artificial Intelligence", 6, 40, "Morning", (
        "Deep Learning", "Deep Learning-Lab", "Natural Language Processing",
        "Natural Language Processing-Lab", "Computer Vision", "Computer Vision-Lab",
        "Big Data Analytics", "Big Data Analytics-Lab", "Ethics in AI",
    )),
    SectionSpec("BSAI-7th", "BSAI", "Artificial Intelligence", 7, 36, "Morning", (
        "Reinforcement Learning", "Reinforcement Learning-Lab", "AI Ethics & Governance",
        "FYP-I", "Elective-I", "Elective-I-Lab", "Professional Practices",
        "Technical Report Writing",
    )),
    SectionSpec("BSAI-8th", "BSAI", "Artificial Intelligence", 8, 20, "Morning", (
        "Artificial Intelligence",
    )),

    # BSSE (Software Engineering) - Semesters 1 to 8 (10 sections)
    SectionSpec("BSSE-1st", "BSSE", "Software Engineering", 1, 56, "Morning", (
        "Programming Fundamentals", "Programming Fundamentals-Lab", "Islamic Studies",
        "AICT", "AICT-Lab", "Applied Physics", "Physics Lab / Applied Phy/DLD Lab",
        "Pre Math-1", "Pakistan Studies", "Functional English",
    )),
    SectionSpec("BSSE-2nd", "BSSE", "Software Engineering", 2, 45, "Morning", (
        "Pre Math II", "Expository Writing", "Discrete Structures",
        "Object Oriented Programming-Lab", "Object Oriented Programming",
        "Ideology and Constitution of Pakistan", "Software Engineering",
        "Calculus & Analytical Geometry",
    )),
    SectionSpec("BSSE-3rd (A)", "BSSE", "Software Engineering", 3, 40, "Morning", (
        "Computer Networks", "Computer Networks-Lab", "Data Structures", "Data Structures-Lab",
        "Intro. to Psychology", "Holy Quran", "Software Requirement Engineering-Lab",
        "Software Requirement Engineering", "Linear Algebra", "Professional Practices",
    )),
    SectionSpec("BSSE-3rd (B)", "BSSE", "Software Engineering", 3, 40, "Morning", (
        "Linear Algebra", "Intro. to Psychology", "Data Structures", "Data Structures-Lab",
        "Professional Practices", "Software Requirement Engineering",
        "Software Requirement Engineering-Lab", "Holy Quran", "Computer Networks",
        "Computer Networks-Lab",
    )),
    SectionSpec("BSSE-4th", "BSSE", "Software Engineering", 4, 45, "Morning", (
        "Entrepreneurship", "Software Design Architecture", "Digital Logic Design",
        "Digital Logic Lab", "Database Systems", "Database Systems Lab",
        "Civics and Community Engagement", "Operating System", "Operating System Lab",
    )),
    SectionSpec("BSSE-5th (A)", "BSSE", "Software Engineering", 5, 40, "Morning", (
        "Human Computer Interaction & Computer Graphics", "HCI & CG Lab",
        "Analysis of Algorithm", "Software Construction and Development",
        "Software Construction & Devel. Lab", "Digital Logic Design", "Digital Logic Lab",
        "Web Engineering", "Web Engineering Lab", "Computer Networks", "Computer Networks-Lab",
    )),
    SectionSpec("BSSE-5th (B)", "BSSE", "Software Engineering", 5, 40, "Morning", (
        "Digital Logic Design", "Digital Logic Lab", "Computer Networks", "Computer Networks-Lab",
        "Software Construction and Development", "Software Construction & Devel. Lab",
        "Human Computer Interaction & Computer Graphics", "HCI & CG Lab",
        "Analysis of Algorithm", "Web Engineering", "Web Engineering-Lab",
    )),
    SectionSpec("BSSE-6th", "BSSE", "Software Engineering", 6, 44, "Morning", (
        "FYP Lab", "Technical & Business Writing", "Artificial Intelligence",
        "Artificial Intelligence-Lab", "Visual Programming", "Visual Programming-Lab",
        "Mobile Application Development", "Mobile Application Development-Lab",
        "Probability & Statistics", "Software Quality Engineering",
        "Software Quality Engineering-Lab",
    )),
    SectionSpec("BSSE-7th", "BSSE", "Software Engineering", 7, 38, "Morning", (
        "Software Project Management", "Software Project Management-Lab",
        "Parallel and Distributed Computing", "Parallel and Distributed Computing-Lab",
        "Computer Organization & Assembly Language",
        "Computer Organization & Assembly Language-Lab",
        "Software Testing", "Software Testing-Lab", "Final Year Project",
        "Web Engineering", "Web Engineering-Lab",
    )),
    SectionSpec("BSSE-8th", "BSSE", "Software Engineering", 8, 36, "Morning", (
        "Game Application Development-Lab", "Chinese Foreign Language",
        "Application Development", "Professional Practices", "Final Year Project",
    )),

    # BSIT (Information Technology) - Semesters 1 to 8 (8 sections)
    SectionSpec("BSIT-1st", "BSIT", "Information Technology", 1, 54, "Morning", (
        "AICT", "AICT-Lab", "Applied Physics", "Applied Phy/DLD Lab",
        "Programming Fundamentals", "Programming Fundamentals-Lab",
        "Functional English", "Pre Math-1", "Pakistan Studies", "Islamic Studies",
    )),
    SectionSpec("BSIT-2nd", "BSIT", "Information Technology", 2, 45, "Morning", (
        "Pre Math II", "Expository Writing", "Discrete Structures",
        "Object Oriented Programming-Lab", "Object Oriented Programming",
        "Ideology and Constitution of Pakistan", "Software Engineering",
        "Calculus & Analytical Geometry",
    )),
    SectionSpec("BSIT-3rd", "BSIT", "Information Technology", 3, 42, "Morning", (
        "Intro. to Psychology", "Data Structures", "Data Structures-Lab",
        "Linear Algebra", "Holy Quran", "Computer Networks", "Computer Networks-Lab",
        "Digital Logic Design", "Digital Logic Lab", "Professional Practices",
    )),
    SectionSpec("BSIT-4th", "BSIT", "Information Technology", 4, 44, "Morning", (
        "Software Requirement Engineering", "Software Requirement Engineering-Lab",
        "Entrepreneurship", "Database Systems", "Database Systems Lab",
        "Civics and Community Engagement", "Multivariable Calculus",
        "Operating System", "Operating System Lab", "FYP Lab",
    )),
    SectionSpec("BSIT-5th", "BSIT", "Information Technology", 5, 40, "Morning", (
        "Applied Phy/DLD Lab", "Analysis of Algorithm",
        "System & Network Administration", "System & Network Administration-Lab",
        "Database Administration & Management", "Database Administration & Management-Lab",
        "Information Security", "Information Security Lab",
        "Digital Marketing", "Digital Logic Design",
    )),
    SectionSpec("BSIT-6th", "BSIT", "Information Technology", 6, 40, "Morning", (
        "IT Infrastructure", "IT Infrastructure-Lab",
        "Mobile Application Development", "Mobile Application Development-Lab",
        "Probability & Statistics", "Technical & Business Writing",
        "Artificial Intelligence", "Artificial Intelligence-Lab",
        "Web Technologies", "Web Technologies-Lab", "FYP Lab",
    )),
    SectionSpec("BSIT-7th", "BSIT", "Information Technology", 7, 38, "Morning", (
        "Parallel and Distributed Computing", "Parallel and Distributed Computing-Lab",
        "Virtual System Services", "Virtual System Services Lab",
        "Software Project Management", "Software Project Management-Lab",
        "Internet of Things", "Computer Organization & Assembly Language",
        "Computer Organization & Assembly Language-Lab", "Final Year Project",
    )),
    SectionSpec("BSIT-8th", "BSIT", "Information Technology", 8, 35, "Morning", (
        "Fundamentals of DevOps", "Chinese Foreign Language",
        "Professional Practices", "Final Year Project",
    )),
]


def normalize_course_key(name: str) -> str:
    """Normalize spelling/lab variants between Part 2 section subjects and Part 1/3 faculty courses."""
    s = re.sub(r"\s+", " ", name.strip()).lower()
    is_lab = bool(
        re.search(r"(\blab\b|-lab$|\(lab\))", s)
        or "applied phy/dld" in s
        or "physics lab" in s
    )

    aliases = {
        "pre math-1": "pre math-i",
        "pre math i": "pre math-i",
        "pre math ii": "pre math-ii",
        "calculus and analytical geometry": "calculus & analytical geometry",
        "civics and comm. engt.": "civics & community engagement",
        "civics and community engagement": "civics & community engagement",
        "fehm-e-quran 1": "fehm-e-quran",
        "holy quran": "fehm-e-quran",
        "fq ii": "fq ii",
        "applied physics lab": "applied physics lab",
        "physics lab / applied phy/dld lab": "applied physics lab",
        "applied phy/dld lab": "applied physics lab",
        "pf-t": "programming fundamentals",
        "programming fundamentals": "programming fundamentals",
        "pf-lab": "programming fundamentals-lab",
        "programming fundamentals-lab": "programming fundamentals-lab",
        "aict-t": "aict",
        "aict": "aict",
        "aict-lab": "aict-lab",
        "oop-t": "object oriented programming",
        "object oriented programming": "object oriented programming",
        "oop-lab": "object oriented programming-lab",
        "object oriented programming-lab": "object oriented programming-lab",
        "dld-t": "digital logic design",
        "digital logic design": "digital logic design",
        "dld-lab": "digital logic design-lab",
        "digital logic lab": "digital logic design-lab",
        "data structures-t": "data structures",
        "data structures": "data structures",
        "data structures-lab": "data structures-lab",
        "database systems-t": "database systems",
        "database systems": "database systems",
        "database systems-lab": "database systems-lab",
        "database systems lab": "database systems-lab",
        "coal-t": "coal",
        "computer organization & assembly language": "coal",
        "coal-lab": "coal-lab",
        "co&al-lab": "coal-lab",
        "computer organization & assembly language-lab": "coal-lab",
        "artificial intelligence-t": "artificial intelligence",
        "artificial intelligence": "artificial intelligence",
        "artificial intelligence lab": "artificial intelligence-lab",
        "artificial intelligence-lab": "artificial intelligence-lab",
        "operating system-t": "operating system",
        "operating system": "operating system",
        "operating system-lab": "operating system-lab",
        "operating system lab": "operating system-lab",
        "computer networks-t": "computer networks",
        "computer networks": "computer networks",
        "computer networks-lab": "computer networks-lab",
        "web engineering": "web engineering",
        "web engineering-lab": "web engineering-lab",
        "web engineering lab": "web engineering-lab",
        "web technology": "web technology",
        "web technology-lab": "web technology-lab",
        "web technologies": "web technologies",
        "web technologies-lab": "web technologies-lab",
        "hci & cg-t": "hci & computer graphics",
        "human computer interaction & computer graphics": "hci & computer graphics",
        "hci & cg-lab": "hci & computer graphics-lab",
        "hci & cg lab": "hci & computer graphics-lab",
        "p&dc": "p&dc",
        "parallel and distributed computing": "p&dc",
        "p&dc-lab": "p&dc-lab",
        "parallel and distributed computing-lab": "p&dc-lab",
        "sw testing & qa-t": "software testing",
        "software testing": "software testing",
        "sw testing & qa-lab": "software testing-lab",
        "software testing-lab": "software testing-lab",
        "software construction and development": "software const. & devel.",
        "software construction & devel. lab": "software const. & devel.-lab",
        "compiler construction": "compiler construction",
        "compiler construction lab": "compiler construction-lab",
        "computer architecture": "computer architecture",
        "computer architecture-lab": "computer architecture-lab",
        "advanced dbms": "advanced dbms",
        "advanced dbms-lab": "advanced dbms-lab",
        "machine learning-t": "machine learning",
        "machine learning-lab": "machine learning-lab",
        "programming for ai": "programming for ai",
        "programming for ai-lab": "programming for ai-lab",
        "ann & dl-t": "ann & dl",
        "ann & dl-lab": "ann & dl-lab",
        "kr & r-t": "kr & r",
        "kr & r-lab": "kr & r-lab",
        "advanced programming (vp)": "advanced programming (vp)",
        "advanced programming (vp)-lab": "advanced programming (vp)-lab",
        "visual programming": "visual programming",
        "visual programming-lab": "visual programming-lab",
        "mobile application development": "mobile application development",
        "mobile application development-lab": "mobile application development-lab",
        "technical and business writing": "technical & business writing",
        "technical & business writing": "technical & business writing",
        "probability & statistics": "probability & statistics",
        "statistics and probability": "statistics and probability",
        "advance statistics": "advance statistics",
        "advance statistics-lab": "advance statistics-lab",
        "software requirement engineering": "software requirement engineering",
        "software requirement engineering-lab": "software requirement engineering-lab",
        "software quality engineering": "software quality engineering",
        "software quality engineering-lab": "software quality engineering-lab",
        "software project management": "software project management",
        "software project management-lab": "software project management-lab",
        "database administration & management": "database administration & management",
        "database administration & management-lab": "database administration & management-lab",
        "system & network administration": "system & network administration",
        "system & network administration-lab": "system & network administration-lab",
        "information security": "information security",
        "information security lab": "information security-lab",
        "it infrastructure": "it infrastructure",
        "it infrastructure-lab": "it infrastructure-lab",
        "virtual system services": "virtual system services",
        "virtual system services lab": "virtual system services-lab",
        "game application development-lab": "game application development-lab",
        "internet of things": "internet of things (iot)",
        "fyp lab": "fyp lab",
        "final year project": "fyp lab",
    }
    if s in aliases:
        return aliases[s]
    if is_lab and not s.endswith("-lab"):
        return s.replace(" lab", "-lab")
    return s


# Course-to-candidate-instructors map derived directly from PDF Part 1 & Part 3
COURSE_TEACHER_MAP: dict[str, tuple[str, ...]] = {
    "accounting fundamentals": ("Mr. Muhammad Mounas Samim",),
    "advance statistics": ("Ms. Misbah Chaudhry", "Dr. Aqsa Nazir"),
    "advance statistics-lab": ("Ms. Misbah Chaudhry", "Dr. Aqsa Nazir"),
    "advanced dbms": ("Ms. Bushra Majeed",),
    "advanced dbms-lab": ("Ms. Bushra Majeed",),
    "advanced programming (vp)": ("Mr. Zubair Afzal",),
    "advanced programming (vp)-lab": ("Mr. Zubair Afzal",),
    "aict": ("Dr. Muhammad Arslan Rauf", "Ms. Ayesha Ayub", "Ms. Kainat Amjad", "Ms. Rabia Maqbool"),
    "aict-lab": ("Ms. Faiza", "Ms. Kainat Amjad", "Ms. Sehar Elahi", "Ms. Wajiha Saleem", "Ms. Rabia Maqbool"),
    "analysis of algorithm": ("Dr. Muhammad Pervez Akhtar", "Mr. Naveed Anjum", "Mr. Usman Rasheed", "Ms. Kainat Amjad"),
    "ann & dl": ("Ms. Naila Nawaz",),
    "ann & dl-lab": ("Ms. Naila Nawaz",),
    "application development": ("Mr. Ahsan Aftab",),
    "applied physics": ("Dr. Tahira Ahmed",),
    "applied physics lab": ("Dr. Tahira Ahmed",),
    "artificial intelligence": ("Mr. Awais Shaukat", "Mr. Usama Shazore"),
    "artificial intelligence-lab": ("Mr. Usama Shazore", "Ms. Noor Eman"),
    "automata theory": ("Mr. Muhammad Sami Aqeel", "Ms. Kalsoom Fatima"),
    "calculus & analytical geometry": ("Dr. Aqsa Nazir", "Dr. Rabia"),
    "chinese foreign language": ("Mr. Muhammad Arshad",),
    "civics & community engagement": ("Ms. Tayyeba Shahzadi", "Ms. Fatima Nisar"),
    "coal": ("Mr. Awais Shaukat", "Mr. Usman Rasheed", "Ms. Sana Saeed"),
    "coal-lab": ("Ms. Sana Saeed", "Ms. Sehar Elahi", "Mr. Usman Rasheed"),
    "compiler construction": ("Ms. Kalsoom Fatima",),
    "compiler construction-lab": ("Ms. Kalsoom Fatima",),
    "computer architecture": ("Ms. Sajeela Bano",),
    "computer architecture-lab": ("Ms. Sajeela Bano",),
    "computer networks": ("Dr. Muhammad Arslan Rauf", "Ms. Hina Zafar", "Ms. Naila Batool", "Ms. Saba Akram"),
    "computer networks-lab": ("Ms. Naila Batool", "Ms. Saba Akram"),
    "data structures": ("Mr. Aized Amin Soofi", "Mr. Asad Shakoor", "Mr. H.M. Adnan Asghar", "Ms. Bushra Majeed"),
    "data structures-lab": ("Mr. Asad Shakoor", "Mr. H.M. Adnan Asghar", "Mr. Salman Shahid", "Mr. Syead Ali Hamza"),
    "database administration & management": ("Mr. Asad Shakoor",),
    "database administration & management-lab": ("Mr. Asad Shakoor",),
    "database systems": ("Mr. Muhammad Azeem", "Mr. Salman Khizer", "Ms. Bushra Majeed"),
    "database systems-lab": ("Mr. Salman Shahid", "Ms. Faiza", "Ms. Rabia Maqbool"),
    "digital logic design": ("Mr. Awais Shaukat", "Ms. Kalsoom Fatima", "Ms. Kainat Amjad", "Ms. Sana Saeed"),
    "digital logic design-lab": ("Mr. Awais Shaukat", "Ms. Noor Eman", "Ms. Sehar Elahi", "Ms. Kainat Amjad", "Ms. Sana Saeed"),
    "digital marketing": ("Mr. Muhammad Azeem", "Mr. Rao Umer Farooq", "Ms. Ayesha Ayub", "Ms. Sara Naeem"),
    "discrete structures": ("Dr. Muhammad Abdul Basit", "Mr. Rao Umer Farooq"),
    "economics for computing": ("Mr. Hassan Raza",),
    "entrepreneurship": ("Ms. Saba Tanveer",),
    "expository writing": ("Ms. Mahin Bhatti", "Ms. Rubeela Alam"),
    "fehm-e-quran": ("Dr. Innayat Ullah",),
    "fq ii": ("Ms. Sara Naeem", "Dr. Innayat Ullah"),
    "functional english": ("Ms. Mahin Bhatti", "Ms. Maida Zafar", "Ms. Rubeela Alam", "Ms. Zubia Shakeel"),
    "fundamentals of devops": ("Dr. Naeem Raza",),
    "fyp lab": ("Mr. Salman Shahid",),
    "game application development-lab": ("Mr. Ahsan Aftab",),
    "hci & computer graphics": ("Ms. Bushra Majeed", "Mr. Muhammad Umar"),
    "hci & computer graphics-lab": ("Ms. Noor Eman", "Mr. Muhammad Umar"),
    "ideology and constitution of pakistan": ("Dr. Muhammad Nawaz",),
    "information security": ("Mr. Rao Umer Farooq",),
    "information security-lab": ("Mr. Rao Umer Farooq",),
    "internet of things (iot)": ("Dr. Naeem Raza", "Mr. Usman Rasheed"),
    "intro. to psychology": ("Ms. Aneela Nazir", "Ms. Tayyeba Shahzadi"),
    "islamic studies": ("Mr. Kaleem Abbas",),
    "it infrastructure": ("Ms. Ambreen Ramay",),
    "it infrastructure-lab": ("Ms. Ambreen Ramay",),
    "kr & r": ("Mr. Zubair Afzal",),
    "kr & r-lab": ("Mr. Salman Shahid",),
    "linear algebra": ("Dr. Rabia", "Ms. Nousheen Zafar", "Ms. Tayyeba Shahzadi"),
    "machine learning": ("Ms. Saira Ishtiaq",),
    "machine learning-lab": ("Ms. Saira Ishtiaq",),
    "mobile application development": ("Mr. Ehtisham Hassan", "Mr. Zubair Afzal"),
    "mobile application development-lab": ("Mr. Ehtisham Hassan", "Mr. Zubair Afzal"),
    "multivariable calculus": ("Dr. Muhammad Abdul Basit", "Ms. Nousheen Zafar", "Ms. Tayyeba Shahzadi"),
    "object oriented programming": ("Mr. Hamid Nawaz", "Ms. Sara Naeem"),
    "object oriented programming-lab": ("Mr. Hamid Nawaz", "Ms. Sehar Elahi"),
    "operating system": ("Mr. Hamid Nawaz", "Ms. Ayesha Ayub"),
    "operating system-lab": ("Ms. Ayesha Ayub", "Ms. Faiza"),
    "p&dc": ("Ms. Hina Zafar", "Ms. Naila Nawaz"),
    "p&dc-lab": ("Ms. Faiza", "Ms. Hina Zafar"),
    "pakistan studies": ("Dr. Muhammad Arslan Rauf", "Dr. Muhammad Nawaz"),
    "pre math-i": ("Dr. Aqsa Nazir",),
    "pre math-ii": ("Dr. Aqsa Nazir",),
    "probability & statistics": ("Dr. Aqsa Nazir", "Ms. Misbah Chaudhry"),
    "professional practices": (
        "Mr. Asad Shakoor", "Mr. Hamid Nawaz", "Mr. Naveed Anjum",
        "Mr. Usama Shazore", "Ms. Ayesha Ayub", "Ms. Sara Naeem", "Ms. Sehrish Maqbool",
    ),
    "programming for ai": ("Ms. Saira Ishtiaq",),
    "programming for ai-lab": ("Ms. Saira Ishtiaq",),
    "programming fundamentals": ("Mr. Muhammad Sami Aqeel", "Ms. Naila Nawaz", "Ms. Sehrish Maqbool"),
    "programming fundamentals-lab": ("Mr. Muhammad Sami Aqeel", "Ms. Noor Eman", "Mr. H.M. Adnan Asghar", "Mr. Usama Shazore"),
    "software const. & devel.": ("Ms. Rabia Maqbool",),
    "software const. & devel.-lab": ("Ms. Rabia Maqbool",),
    "software design architecture": ("Mr. Salman Khizer",),
    "software engineering": ("Mr. Salman Khizer", "Mr. Subhan Arif", "Ms. Kalsoom Fatima"),
    "software project management": ("Mr. Ehtisham Hassan",),
    "software project management-lab": ("Mr. Ehtisham Hassan",),
    "software quality engineering": ("Mr. Muhammad Umar",),
    "software quality engineering-lab": ("Mr. Muhammad Umar",),
    "software requirement engineering": ("Mr. Muhammad Umer Ghani",),
    "software requirement engineering-lab": ("Mr. Muhammad Umer Ghani",),
    "software testing": ("Ms. Saba Akram", "Mr. Naveed Anjum"),
    "software testing-lab": ("Ms. Saba Akram", "Mr. Naveed Anjum"),
    "statistics and probability": ("Ms. Misbah Chaudhry", "Dr. Aqsa Nazir"),
    "system & network administration": ("Ms. Ambreen Ramay",),
    "system & network administration-lab": ("Ms. Ambreen Ramay",),
    "technical & business writing": ("Ms. Aneela Zaheer", "Ms. Tehmina Tahi"),
    "virtual system services": ("Ms. Ambreen Ramay",),
    "virtual system services-lab": ("Ms. Ambreen Ramay",),
    "visual programming": ("Mr. Usama Shazore",),
    "visual programming-lab": ("Mr. Usama Shazore",),
    "web engineering": ("Mr. Ahsan Aftab", "Ms. Naila Nawaz"),
    "web engineering-lab": ("Mr. Ahsan Aftab", "Mr. Syead Ali Hamza"),
    "web technologies": ("Ms. Naila Batool",),
    "web technologies-lab": ("Ms. Naila Batool",),
    "web technology": ("Mr. Muhammad Azeem",),
    "web technology-lab": ("Mr. Syead Ali Hamza",),
}


def get_candidate_teachers(subject_name: str) -> tuple[str, ...]:
    """Return candidate instructors for a section's subject name."""
    key = normalize_course_key(subject_name)
    teachers = COURSE_TEACHER_MAP.get(key)
    if teachers:
        return teachers
    return ("Visiting Faculty",)


def export_dataset_json(output_path: Path | None = None) -> Path:
    """Persist the complete Fall 2026 classrooms, faculty, and sections dataset to JSON."""
    if output_path is None:
        output_path = Path(__file__).resolve().parent / "campus_dataset.json"
    payload = {
        "term": "Fall 2026",
        "university": "NUML University Faisalabad",
        "summary": {
            "total_classrooms": len(CLASSROOMS_SPEC),
            "total_faculty": len(FACULTY_DATA),
            "total_programs": 4,
            "total_sections": len(SECTIONS_DATA),
        },
        "classrooms": [asdict(r) for r in CLASSROOMS_SPEC],
        "faculty": [asdict(f) for f in FACULTY_DATA],
        "sections": [asdict(s) for s in SECTIONS_DATA],
        "course_teacher_index": {k: list(v) for k, v in COURSE_TEACHER_MAP.items()},
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path
