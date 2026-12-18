from datetime import timedelta

from django.urls import path
from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsManager

from .forms import ReportForm
from .services import build_report
from .views import csv_response


def get_period(params):
    """Период из ?date_from=&date_to= (ГГГГ-ММ-ДД). Без дат — последние 30 дней.
    Неверный период — 400 (правило модуля М4)."""
    if not params.get("date_from") and not params.get("date_to"):
        today = timezone.localdate()
        return today - timedelta(days=29), today
    form = ReportForm(params)
    if not form.is_valid():
        raise serializers.ValidationError(
            {("non_field_errors" if field == "__all__" else field): errors
             for field, errors in form.errors.items()}
        )
    return form.cleaned_data["date_from"], form.cleaned_data["date_to"]


class ReportView(APIView):
    """Отчёт менеджера: выручка по дням, заказы по статусам, топ-10 изделий."""

    permission_classes = [IsManager]

    def get(self, request):
        date_from, date_to = get_period(request.query_params)
        data = build_report(date_from, date_to)
        return Response({
            "date_from": date_from,
            "date_to": date_to,
            "total_revenue": data["total_revenue"],
            "total_orders": data["total_orders"],
            "days": data["days"],
            "statuses": [{"label": label, "count": count} for label, count in data["statuses"]],
            "top": data["top"],
        })


class ReportCsvView(APIView):
    permission_classes = [IsManager]

    def get(self, request):
        return csv_response(*get_period(request.query_params))


urlpatterns = [
    path("", ReportView.as_view(), name="report"),
    path("csv/", ReportCsvView.as_view(), name="report-csv"),
]
