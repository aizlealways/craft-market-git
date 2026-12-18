from decimal import Decimal

from django.conf import settings
from django.db import models

from catalog.models import Product


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        IN_PROGRESS = "in_progress", "В работе"
        COMPLETED = "completed", "Выполнен"
        CANCELLED = "cancelled", "Отменён"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Покупатель",
    )
    status = models.CharField(
        "Статус", max_length=20, choices=Status.choices, default=Status.NEW
    )
    full_name = models.CharField("Имя получателя", max_length=150)
    phone = models.CharField("Телефон", max_length=20)
    address = models.CharField("Адрес доставки", max_length=255)
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "заказ"
        verbose_name_plural = "заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.pk}"

    @property
    def total(self):
        return sum((item.total for item in self.items.all()), Decimal("0"))

    @property
    def can_be_cancelled(self):
        """Отменить можно, пока ни одна позиция не взята мастером в работу."""
        return (
            self.status == self.Status.NEW
            and not self.items.exclude(status=OrderItem.Status.NEW).exists()
        )


class OrderItem(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        CONFIRMED = "confirmed", "Подтверждена мастером"
        SHIPPED = "shipped", "Отправлена"
        DELIVERED = "delivered", "Доставлена"
        CANCELLED = "cancelled", "Отменена"

    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", verbose_name="Заказ"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="Изделие",
    )
    product_name = models.CharField("Название на момент заказа", max_length=200)
    price = models.DecimalField("Цена на момент заказа, ₽", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField("Количество")
    status = models.CharField(
        "Статус", max_length=20, choices=Status.choices, default=Status.NEW
    )

    class Meta:
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказа"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0), name="orderitem_quantity_positive"
            ),
            models.UniqueConstraint(
                fields=["order", "product"], name="orderitem_unique_product_per_order"
            ),
        ]

    def __str__(self):
        return f"{self.product_name} × {self.quantity}"

    @property
    def total(self):
        return self.price * self.quantity