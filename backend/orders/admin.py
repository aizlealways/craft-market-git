from django.contrib import admin, messages

from .models import Order, OrderItem
from .services import OrderError, change_item_status


def apply_status(modeladmin, request, items, new_status):
    """Переводит позиции в новый статус только по допустимым переходам."""
    changed = 0
    for item in items:
        try:
            change_item_status(item, new_status)
        except OrderError as error:
            modeladmin.message_user(request, str(error), level=messages.WARNING)
        else:
            changed += 1
    modeladmin.message_user(request, f"Изменено позиций: {changed}")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = ("product_name", "price", "quantity", "status")
    readonly_fields = ("product_name", "price", "quantity", "status")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "full_name", "status", "total_display", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "full_name", "phone")
    readonly_fields = (
        "user", "status", "full_name", "phone", "address",
        "comment", "created_at", "total_display",
    )
    inlines = [OrderItemInline]
    actions = ["confirm_items", "cancel_items"]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user").prefetch_related("items")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Сумма, ₽")
    def total_display(self, obj):
        return obj.total

    @admin.action(description="Подтвердить новые позиции выбранных заказов", permissions=["change"])
    def confirm_items(self, request, queryset):
        items = OrderItem.objects.filter(order__in=queryset, status=OrderItem.Status.NEW)
        apply_status(self, request, items, OrderItem.Status.CONFIRMED)

    @admin.action(description="Отменить неотправленные позиции выбранных заказов", permissions=["change"])
    def cancel_items(self, request, queryset):
        items = OrderItem.objects.filter(
            order__in=queryset,
            status__in=[OrderItem.Status.NEW, OrderItem.Status.CONFIRMED],
        )
        apply_status(self, request, items, OrderItem.Status.CANCELLED)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product_name", "quantity", "price", "status")
    list_filter = ("status",)
    search_fields = ("product_name", "order__full_name")
    list_select_related = ("order",)
    readonly_fields = ("order", "product", "product_name", "price", "quantity", "status")
    actions = ["confirm", "ship", "deliver", "cancel"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Подтвердить", permissions=["change"])
    def confirm(self, request, queryset):
        apply_status(self, request, queryset, OrderItem.Status.CONFIRMED)

    @admin.action(description="Отметить отправленными", permissions=["change"])
    def ship(self, request, queryset):
        apply_status(self, request, queryset, OrderItem.Status.SHIPPED)

    @admin.action(description="Отметить доставленными", permissions=["change"])
    def deliver(self, request, queryset):
        apply_status(self, request, queryset, OrderItem.Status.DELIVERED)

    @admin.action(description="Отменить (изделие вернётся на склад)", permissions=["change"])
    def cancel(self, request, queryset):
        apply_status(self, request, queryset, OrderItem.Status.CANCELLED)
