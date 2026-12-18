from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.cart import Cart

from .forms import CheckoutForm
from .models import Order
from .services import OrderError, cancel_order, create_order


@login_required
def checkout(request):
    cart = Cart(request)
    lines = cart.lines()
    if not lines:
        messages.info(request, "Корзина пуста.")
        return redirect("cart:detail")

    initial = {"full_name": request.user.get_full_name(), "phone": request.user.phone}
    form = CheckoutForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        items = {line.product.pk: line.quantity for line in lines}
        try:
            order = create_order(request.user, items, form.cleaned_data)
        except OrderError as error:
            messages.error(request, str(error))
            return redirect("cart:detail")
        cart.clear()
        messages.success(request, f"Заказ №{order.pk} оформлен.")
        return redirect("orders:detail", pk=order.pk)

    context = {"form": form, "lines": lines, "total": sum(line.total for line in lines)}
    return render(request, "orders/checkout.html", context)


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), pk=pk, user=request.user
    )
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
@require_POST
def order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    try:
        cancel_order(order)
    except OrderError as error:
        messages.error(request, str(error))
    else:
        messages.success(request, f"Заказ №{order.pk} отменён.")
    return redirect("orders:detail", pk=order.pk)