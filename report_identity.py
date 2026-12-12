"""Shared report details supplied by the student; environment overrides allowed."""
import os

AUTHOR_NAME = os.environ.get("TRADE_REPORT_AUTHOR", "Thay Thay Wong")
AFFILIATION = os.environ.get("TRADE_REPORT_AFFILIATION", "BBA in Accounting, Department of Accounting\nDaffodil International University")
COURSE_NAME = os.environ.get("TRADE_REPORT_COURSE", "Application of Python in Business")
COURSE_CODE = "0613-201"
SEMESTER = "5th semester"
TEACHER_NAME = "S.K.M Shadekul Islam"

def author_lines():
    return [AUTHOR_NAME, *AFFILIATION.splitlines(), SEMESTER,
            f"Course: {COURSE_NAME} ({COURSE_CODE})",
            f"Course teacher: {TEACHER_NAME}"]
