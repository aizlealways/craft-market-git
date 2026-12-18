from decimal import Decimal

from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncDate

from orders.models import Order, OrderItem

# Сумма позиции: цена на момент заказа × количество (считается в базе).
REVENUE = ExpressionWrapper(
    F("price") * F("quantity"),
    output_field=DecimalField(max_digits=14, decimal_places=2),
)


def build_report(date_from, date_to):
    """Считает отчёт за период. Все расчёты — агрегатами в базе данных."""
    items = OrderItem.objects.filter(
        order__created_at__date__gte=date_from,
        order__created_at__date__lte=date_to,
    ).exclude(status=OrderItem.Status.CANCELLED)

    days = list(
        items.annotate(day=TruncDate("order__created_at"))
        .values("day")
        .annotate(revenue=Sum(REVENUE), orders=Count("order", distinct=True))
        .order_by("day")
    )
    totals = items.aggregate(revenue=Sum(REVENUE), orders=Count("order", distinct=True))

    counts = dict(
        Order.objects.filter(
            created_at__date__gte=date_from, created_at__date__lte=date_to
        )
        .order_by()
        .values_list("status")
        .annotate(count=Count("pk"))
    )
    statuses = [(label, counts.get(value, 0)) for value, label in Order.Status.choices]

    top = list(
        items.values("product_id", name=F("product__name"))
        .annotate(revenue=Sum(REVENUE), quantity=Sum("quantity"))
        .order_by("-revenue", "name")[:10]
    )

    return {
        "days": days,
        "total_revenue": totals["revenue"] or Decimal("0"),
        "total_orders": totals["orders"],
        "statuses": statuses,
        "top": top,
    }