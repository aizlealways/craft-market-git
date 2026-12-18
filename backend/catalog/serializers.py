from rest_framework import serializers

from .models import Category, Master, Material, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ["id", "name"]


class MasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master
        fields = ["id", "name", "description"]


class ProductSerializer(serializers.ModelSerializer):
    """Изделие в каталоге."""

    master = serializers.CharField(source="master.name")
    master_id = serializers.IntegerField()
    category = serializers.CharField(source="category.name")
    category_slug = serializers.CharField(source="category.slug")
    material = serializers.CharField(source="material.name")

    class Meta:
        model = Product
        fields = [
            "id", "name", "price", "stock", "image", "master", "master_id",
            "category", "category_slug", "material",
        ]


class ProductDetailSerializer(ProductSerializer):
    master_description = serializers.CharField(source="master.description")

    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + ["description", "master_description"]
