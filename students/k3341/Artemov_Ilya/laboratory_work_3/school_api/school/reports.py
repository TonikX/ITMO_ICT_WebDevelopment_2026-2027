from decimal import Decimal, ROUND_HALF_UP
from html import escape
from io import BytesIO
from pathlib import Path

from django.db.models import Avg, Count
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import QuarterGrade
from .serializers import QuarterSerializer, TeacherSerializer


def rounded_average(value):
    if value is None:
        return None
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def build_performance(school_class, quarter):
    assignments = list(school_class.teaching_assignments.filter(quarter=quarter).select_related("subject").order_by(
        "subject__name", "subject_id",
    ))
    enrollments = list(school_class.enrollments.filter(quarter=quarter).select_related("student"))
    grades = QuarterGrade.objects.filter(
        enrollment__school_class=school_class, enrollment__quarter=quarter,
        teaching_assignment__school_class=school_class, teaching_assignment__quarter=quarter,
    )
    values = {(row.enrollment_id, row.teaching_assignment_id): row.value for row in grades}
    subject_averages = {
        row["teaching_assignment_id"]: row
        for row in grades.values("teaching_assignment_id").annotate(average=Avg("value"), graded_students=Count("id"))
    }
    summary = grades.aggregate(overall_average=Avg("value"), grade_count=Count("id"))
    subjects = []
    for assignment in assignments:
        average = subject_averages.get(assignment.pk, {})
        subjects.append({
            "id": assignment.subject_id,
            "name": assignment.subject.name,
            "average": rounded_average(average.get("average")),
            "graded_students": average.get("graded_students", 0),
        })
    return {
        "school_class": {
            "id": school_class.pk, "label": school_class.label, "academic_year": school_class.academic_year,
            "class_teacher": TeacherSerializer(school_class.class_teacher).data if school_class.class_teacher else None,
        },
        "quarter": QuarterSerializer(quarter).data,
        "student_count": len(enrollments),
        "subjects": subjects,
        "students": [{
            "id": enrollment.student_id, "last_name": enrollment.student.last_name,
            "first_name": enrollment.student.first_name,
            "grades": {str(assignment.subject_id): values.get((enrollment.pk, assignment.pk))
                       for assignment in assignments},
        } for enrollment in enrollments],
        "overall_average": rounded_average(summary["overall_average"]),
        "grade_count": summary["grade_count"],
    }


def render_performance_pdf(data):
    fonts = Path(__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("SchoolSans", str(fonts / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("SchoolSans-Bold", str(fonts / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFontFamily("SchoolSans", normal="SchoolSans", bold="SchoolSans-Bold")
    output = BytesIO()
    page_width, _ = landscape(A4)
    document = SimpleDocTemplate(
        output, pagesize=landscape(A4), leftMargin=32, rightMargin=32,
        topMargin=30, bottomMargin=32, title="Ведомость успеваемости класса",
    )
    body_style = ParagraphStyle("body", fontName="SchoolSans", fontSize=10, leading=15, spaceAfter=6)
    heading_style = ParagraphStyle("title", parent=body_style, fontName="SchoolSans-Bold", fontSize=16, leading=21)
    cell_style = ParagraphStyle("cell", fontName="SchoolSans", fontSize=9, leading=13)

    def text(value, style=body_style):
        return Paragraph(escape(str(value)), style)

    def mark(value):
        return "-" if value is None else str(value)

    group = data["school_class"]
    quarter = data["quarter"]
    supervisor = group["class_teacher"]
    supervisor_name = "не назначен"
    if supervisor:
        supervisor_name = " ".join(filter(None, [supervisor["last_name"], supervisor["first_name"], supervisor["patronymic"]]))
    story = []
    subjects = data["subjects"]
    chunks = [subjects[start:start + 6] for start in range(0, len(subjects), 6)] or [[]]
    for page, selected_subjects in enumerate(chunks):
        if page:
            story.append(PageBreak())
        story.extend([
            text(f"Успеваемость класса {group['label']}", heading_style),
            text(f"Учебный год {group['academic_year']}/{group['academic_year'] + 1}. Четверть {quarter['number']}."),
            text(f"Классный руководитель - {supervisor_name}. Всего учеников - {data['student_count']}."),
            Spacer(1, 8),
        ])
        rows = [["№", "Ученик", *[subject["name"] for subject in selected_subjects]]]
        for number, student in enumerate(data["students"], start=1):
            rows.append([number, f"{student['last_name']} {student['first_name']}", *[
                mark(student["grades"][str(subject["id"])]) for subject in selected_subjects
            ]])
        rows.append(["", "Средний балл", *[mark(subject["average"]) for subject in selected_subjects]])
        widths = [28, 210]
        if selected_subjects:
            widths.extend([(page_width - 64 - sum(widths)) / len(selected_subjects)] * len(selected_subjects))
        table = Table([[text(value, cell_style) for value in row] for row in rows],
                      colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), .5, colors.HexColor("#b4bec7")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e7eff6")),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f0f4f7")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.extend([
            table, Spacer(1, 10),
            text(f"Средний балл класса - {mark(data['overall_average'])}. Выставлено оценок - {data['grade_count']}."),
            text("Средние рассчитаны по выставленным оценкам. Прочерк означает отсутствие оценки."),
        ])

    def footer(canvas, doc):
        canvas.setFont("SchoolSans", 9)
        canvas.drawRightString(page_width - 32, 17, str(doc.page))

    document.build(story, onFirstPage=footer, onLaterPages=footer)
    return output.getvalue()
