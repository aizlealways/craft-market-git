from django.db import transaction
from django.db.models import F

from catalog.models import Product

from .models import Order, OrderItem


class OrderError(Exception):
    """Ошибка работы с заказом. Текст можно показать пользователю."""


# Допустимые переходы статуса позиции заказа.
ITEM_TRANSITIONS = {
    OrderItem.Status.NEW: {OrderItem.Status.CONFIRMED, OrderItem.Status.CANCELLED},
    OrderItem.Status.CONFIRMED: {OrderItem.Status.SHIPPED, OrderItem.Status.CANCELLED},
    OrderItem.Status.SHIPPED: {OrderItem.Status.DELIVERED},
    OrderItem.Status.DELIVERED: set(),
    OrderItem.Status.CANCELLED: set(),
}


@transaction.atomic
def create_order(user, cart_items, order_data):
    """Создаёт заказ из корзины в одной транзакции.

    cart_items — словарь {id изделия: количество}.
    При любой ошибке все изменения откатываются.
    """
    if not cart_items:
        raise OrderError("Корзина пуста.")

    products = {
        product.pk: product
        for product in Product.objects.select_for_update()
        .filter(pk__in=cart_items.keys())
        .order_by("pk")
    }

    for product_id, quantity in cart_items.items():
        product = products.get(product_id)
        if product is None or not product.is_active:
            raise OrderError("Одно из изделий больше не продаётся.")
        if product.stock < quantity:
            raise OrderError(
                f"Недостаточно изделия «{product.name}»: в наличии {product.stock} шт."
            )

    order = Order.objects.create(user=user, **order_data)

    for product_id, quantity in cart_items.items():
        updated = Product.objects.filter(pk=product_id, stock__gte=quantity).update(
            stock=F("stock") - quantity
        )
        if not updated:
            raise OrderError(
                f"Изделие «{products[product_id].name}» только что закончилось."
            )

    OrderItem.objects.bulk_create(
        OrderItem(
            order=order,
            product=products[product_id],
            product_name=products[product_id].name,
            price=products[product_id].price,
            quantity=quantity,
        )
        for product_id, quantity in cart_items.items()
    )
    return order


@transaction.atomic
def cancel_order(order):
    """Отменяет заказ покупателем и возвращает изделия на склад."""
    order = Order.objects.select_for_update().get(pk=order.pk)
    if not order.can_be_cancelled:
        raise OrderError("Заказ нельзя отменить: мастер уже взял его в работу.")

    for item in order.items.all():
        Product.objects.filter(pk=item.product_id).update(
            stock=F("stock") + item.quantity
        )
    order.items.update(status=OrderItem.Status.CANCELLED)
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status"])


def recalculate_order_status(order):
    """Считает статус заказа по статусам его позиций."""
    statuses = list(order.items.values_list("status", flat=True))
    active = [status for status in statuses if status != OrderItem.Status.CANCELLED]

    if not active:
        new_status = Order.Status.CANCELLED
    elif all(status == OrderItem.Status.DELIVERED for status in active):
        new_status = Order.Status.COMPLETED
    elif any(status != OrderItem.Status.NEW for status in active):
        new_status = Order.Status.IN_PROGRESS
    else:
        new_status = Order.Status.NEW

    if order.status != new_status:
        order.status = new_status
        order.save(update_fields=["status"])


@transaction.atomic
def change_item_status(item, new_status):
    """Переводит позицию заказа в новый статус, если переход допустим.

    Отмена возвращает изделие на склад. После перехода пересчитывается
    статус всего заказа.
    """
    item = OrderItem.objects.select_for_update().get(pk=item.pk)

    if new_status not in ITEM_TRANSITIONS[item.status]:
        raise OrderError(
            f"Позицию «{item.product_name}» нельзя перевести из "
            f"«{item.get_status_display()}» в «{OrderItem.Status(new_status).label}»."
        )

    if new_status == OrderItem.Status.CANCELLED:
        Product.objects.filter(pk=item.product_id).update(
            stock=F("stock") + item.quantity
        )

    item.status = new_status
    item.save(update_fields=["status"])
    recalculate_order_status(item.order)
    return item