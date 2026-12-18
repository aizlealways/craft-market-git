from rest_framework import serializers

from .models import Order, OrderItem
from .services import OrderError, create_order


class OrderItemSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    master = serializers.CharField(source="product.master.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_id", "product_name", "master", "price", "quantity", "total",
                  "status", "status_display"]


class CartItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, max_value=99)


class OrderSerializer(serializers.ModelSerializer):
    """Заказ покупателя. Клиент присылает только изделия, количество и получателя:
    цены, суммы и статусы считает сервер."""

    items = OrderItemSerializer(many=True, read_only=True)
    cart = CartItemSerializer(many=True, write_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    can_be_cancelled = serializers.BooleanField(read_only=True)

    class Meta:
        model = Order
        fields = ["id", "status", "status_display", "full_name", "phone", "address", "comment",
                  "created_at", "items", "cart", "total", "can_be_cancelled"]
        read_only_fields = ["status", "created_at"]

    def validate_cart(self, cart):
        if not cart:
            raise serializers.ValidationError("Корзина пуста.")
        ids = [line["product_id"] for line in cart]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError("Изделие повторяется в заказе.")
        return {line["product_id"]: line["quantity"] for line in cart}

    def create(self, validated_data):
        cart = validated_data.pop("cart")
        try:
            return create_order(self.context["request"].user, cart, validated_data)
        except OrderError as error:
            raise serializers.ValidationError({"cart": [str(error)]})
