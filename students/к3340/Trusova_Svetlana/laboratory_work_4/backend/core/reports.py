from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import Grade, StudyGroup, Subject


def statements(semester, group=None):
    groups = StudyGroup.objects.order_by("code")
    if group:
        groups = groups.filter(pk=group.pk)
    for current in groups:
        subjects = list(Subject.objects.filter(
            lessons__semester=semester, lessons__group=current
        ).order_by("name").distinct().values("id", "name"))
        marks = {(student, subject): mark for student, subject, mark in
                 Grade.objects.filter(student__group=current, semester=semester)
                 .values_list("student_id", "subject_id", "mark")}
        rows = []
        for student in current.students.order_by("last_name", "first_name", "pk"):
            rows.append({
                "id": student.pk, "name": f"{student.last_name} {student.first_name}",
                "marks": [marks.get((student.pk, subject["id"])) for subject in subjects],
            })
        average = None
        if marks:
            average = (Decimal(sum(marks.values())) / len(marks)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP)
        yield {"group": current.code, "group_id": current.pk, "course": current.course,
               "semester": semester.pk, "period": f"{semester.starts_on} — {semester.ends_on}",
               "subjects": subjects, "students": rows, "average": average}


def excel(reports):
    book = Workbook()
    book.remove(book.active)
    for report in reports:
        sheet = book.create_sheet(f"Группа {report['group_id']}")
        sheet.freeze_panes = "C5"
        sheet.sheet_view.showGridLines = False
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.fitToWidth = 1
        sheet.page_setup.fitToHeight = 0
        sheet.print_title_rows = "1:4"
        columns = max(3, 2 + len(report["subjects"]))
        for i in range(1, columns + 1):
            sheet.column_dimensions[get_column_letter(i)].width = (
                10 if i == 1 else 36 if i == 2 else 23)
        for n, text in enumerate([
            f"Сводная ведомость успеваемости · {report['group']}",
            f"Курс {report['course']}     |     Семестр {report['period']}"
        ], 1):
            sheet.merge_cells(start_row=n, start_column=1, end_row=n, end_column=columns)
            cell = sheet.cell(n, 1, text)
            cell.font = Font(size=15 if n == 1 else 11, bold=True, color="193954")
            sheet.row_dimensions[n].height = 26
        sheet.append([])
        sheet.append(["ID", "Студент"] + [item["name"] for item in report["subjects"]])
        for row in report["students"]:
            sheet.append([row["id"], row["name"]] +
                         [x if x is not None else "—" for x in row["marks"]])
        for row in sheet.iter_rows(min_row=4):
            for cell in row:
                header = cell.row == 4
                if isinstance(cell.value, str):
                    cell.data_type = "s"
                cell.alignment = Alignment(horizontal="left" if cell.column == 2 else "center",
                                           vertical="center", wrap_text=True)
                cell.fill = PatternFill("solid", fgColor="23567C" if header else
                                        ("EAF3F8" if cell.row % 2 else "F7FAFC"))
                cell.font = Font(bold=header, color="FFFFFF" if header else "173653")
            sheet.row_dimensions[row[0].row].height = 52 if header else 30
        n = sheet.max_row + 2
        sheet.cell(n, 2, "Средний балл группы").font = Font(bold=True)
        sheet.cell(n, 3, report["average"] if report["average"] is not None
                   else "Нет данных").number_format = "0.00"
    if not book.worksheets:
        book.create_sheet("Сведения").append(["Нет учебных групп"])
    stream = BytesIO()
    book.save(stream)
    response = HttpResponse(stream.getvalue(), content_type=(
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))
    response["Content-Disposition"] = 'attachment; filename="semester.xlsx"'
    return response
