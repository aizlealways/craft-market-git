from decimal import Decimal

from rest_framework import serializers

from catalog.models import Product
from orders.models import OrderItem
from orders.services import ITEM_TRANSITIONS

from .views import BUTTON_LABELS


class FormBooleanField(serializers.BooleanField):
    """В multipart-запросе отсутствующий флажок не должен становиться False."""

    default_empty_html = serializers.empty


class WorkshopProductSerializer(serializers.ModelSerializer):
    """Изделие мастера: создание и изменение, фото отправляется в multipart/form-data."""

    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))
    is_active = FormBooleanField(default=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "category", "category_name", "material", "material_name",
                  "description", "price", "stock", "image", "is_active", "created_at"]
        read_only_fields = ["created_at"]


class WorkshopItemSerializer(serializers.ModelSerializer):
    """Позиция заказа с изделием мастера и допустимыми переходами статуса."""

    order_id = serializers.IntegerField(read_only=True)
    order_created_at = serializers.DateTimeField(source="order.created_at", read_only=True)
    full_name = serializers.CharField(source="order.full_name", read_only=True)
    phone = serializers.CharField(source="order.phone", read_only=True)
    address = serializers.CharField(source="order.address", read_only=True)
    comment = serializers.CharField(source="order.comment", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    actions = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ["id", "order_id", "order_created_at", "full_name", "phone", "address", "comment",
                  "product_name", "price", "quantity", "total", "status", "status_display", "actions"]

    def get_actions(self, item) -> list[dict]:
        allowed = ITEM_TRANSITIONS[item.status]
        return [
            {"status": value, "label": BUTTON_LABELS[value]}
            for value, _ in OrderItem.Status.choices
            if value in allowed
        ]


class ItemStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=OrderItem.Status.choices)
