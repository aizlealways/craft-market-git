from django.contrib import admin

from .models import Category, Master, Material, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Master)
class MasterAdmin(admin.ModelAdmin):
    list_display = ("name", "user")
    search_fields = ("name", "user__username")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "master", "category", "material", "price", "stock", "is_active")
    list_editable = ("price", "stock", "is_active")
    list_filter = ("category", "material", "master", "is_active")
    search_fields = ("name", "master__name")
    actions = ["activate", "deactivate"]

    @admin.action(description="Показывать выбранные изделия в каталоге")
    def activate(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"Включено изделий: {updated}")

    @admin.action(description="Скрыть выбранные изделия из каталога")
    def deactivate(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"Скрыто изделий: {updated}")