import csv
from datetime import timedelta
from urllib.parse import urlencode

from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from .decorators import manager_required
from .forms import ReportForm
from .services import build_report


def money(value):
    """Число с двумя знаками и запятой — так его читает русский Excel."""
    return f"{value:.2f}".replace(".", ",")


def get_period(request):
    """Возвращает форму и период (с, по). По умолчанию — последние 30 дней.

    Если даты введены неверно, период равен None, а ошибки есть в форме.
    """
    if not request.GET.get("date_from") and not request.GET.get("date_to"):
        today = timezone.localdate()
        initial = {"date_from": today - timedelta(days=29), "date_to": today}
        return ReportForm(initial=initial), (initial["date_from"], initial["date_to"])

    form = ReportForm(request.GET)
    if form.is_valid():
        return form, (form.cleaned_data["date_from"], form.cleaned_data["date_to"])
    return form, None


@manager_required
def report(request):
    form, period = get_period(request)
    context = {"form": form}
    if period:
        date_from, date_to = period
        context.update(build_report(date_from, date_to))
        context["date_from"] = date_from
        context["date_to"] = date_to
        context["csv_query"] = urlencode(
            {"date_from": date_from.isoformat(), "date_to": date_to.isoformat()}
        )
    return render(request, "reports/report.html", context)


@manager_required
def report_csv(request):
    form, period = get_period(request)
    if period is None:
        return redirect("reports:index")

    return csv_response(*period)


def csv_response(date_from, date_to):
    """CSV-файл отчёта за период. Используется и сайтом, и API."""
    data = build_report(date_from, date_to)

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = (
        f'attachment; filename="report_{date_from}_{date_to}.csv"'
    )
    response.write("\ufeff")  # метка UTF-8, чтобы Excel правильно показал кириллицу
    writer = csv.writer(response, delimiter=";")

    writer.writerow(
        ["Отчёт за период", date_from.strftime("%d.%m.%Y"), date_to.strftime("%d.%m.%Y")]
    )
    writer.writerow([])
    writer.writerow(["Выручка по дням"])
    writer.writerow(["Дата", "Заказов", "Выручка, ₽"])
    for row in data["days"]:
        writer.writerow([row["day"].strftime("%d.%m.%Y"), row["orders"], money(row["revenue"])])
    writer.writerow(["Итого", data["total_orders"], money(data["total_revenue"])])

    writer.writerow([])
    writer.writerow(["Заказы по статусам"])
    writer.writerow(["Статус", "Заказов"])
    for label, count in data["statuses"]:
        writer.writerow([label, count])

    writer.writerow([])
    writer.writerow(["Топ-10 изделий по выручке"])
    writer.writerow(["Изделие", "Продано, шт.", "Выручка, ₽"])
    for row in data["top"]:
        writer.writerow([row["name"], row["quantity"], money(row["revenue"])])

    return response