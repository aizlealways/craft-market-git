from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product
from orders.models import OrderItem
from orders.services import ITEM_TRANSITIONS, OrderError, change_item_status

from .decorators import master_required
from .forms import ProductForm

BUTTON_LABELS = {
    OrderItem.Status.CONFIRMED: "Подтвердить",
    OrderItem.Status.SHIPPED: "Отправить",
    OrderItem.Status.DELIVERED: "Доставлено",
    OrderItem.Status.CANCELLED: "Отменить",
}


def allowed_transitions(item):
    """Кнопки для позиции: только переходы, допустимые из её текущего статуса."""
    allowed = ITEM_TRANSITIONS[item.status]
    return [
        (value, BUTTON_LABELS[value])
        for value, _ in OrderItem.Status.choices
        if value in allowed
    ]


@master_required
def dashboard(request):
    products = Product.objects.filter(master=request.master).select_related(
        "category", "material"
    )
    return render(request, "workshop/dashboard.html", {"products": products})


@master_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save(commit=False)
        product.master = request.master
        product.save()
        messages.success(request, f"Изделие «{product.name}» добавлено.")
        return redirect("workshop:dashboard")
    context = {"form": form, "title": "Новое изделие"}
    return render(request, "workshop/product_form.html", context)


@master_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk, master=request.master)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Изделие «{product.name}» сохранено.")
        return redirect("workshop:dashboard")
    context = {"form": form, "title": f"Изменить: {product.name}"}
    return render(request, "workshop/product_form.html", context)


@master_required
def item_list(request):
    items = (
        OrderItem.objects.filter(product__master=request.master)
        .select_related("order")
        .order_by("-order__created_at", "pk")
    )
    rows = [(item, allowed_transitions(item)) for item in items]
    return render(request, "workshop/item_list.html", {"rows": rows})


@master_required
@require_POST
def item_status(request, pk):
    item = get_object_or_404(OrderItem, pk=pk, product__master=request.master)
    new_status = request.POST.get("status")
    if new_status not in OrderItem.Status.values:
        messages.error(request, "Неизвестный статус.")
    else:
        try:
            change_item_status(item, new_status)
        except OrderError as error:
            messages.error(request, str(error))
        else:
            messages.success(request, f"Позиция «{item.product_name}»: статус изменён.")
    return redirect("workshop:items")
