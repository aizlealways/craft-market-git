from django.urls import include, path
from rest_framework import filters, generics, permissions, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.routers import DefaultRouter

from .models import Category, Master, Material, Product
from .serializers import (
    CategorySerializer,
    MasterSerializer,
    MaterialSerializer,
    ProductDetailSerializer,
    ProductSerializer,
)


class ProductPagination(PageNumberPagination):
    page_size = 8
    page_size_query_param = "page_size"
    max_page_size = 100


class LowercaseSearchFilter(filters.SearchFilter):
    """SQLite не переводит кириллицу в нижний регистр, поэтому ищем по search_text
    (название и описание в нижнем регистре) и приводим к нему запрос."""

    def get_search_terms(self, request):
        return [term.lower() for term in super().get_search_terms(request)]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: ?search=, ?category=<slug>, ?master=<id>, ?material=<id>, ?in_stock=1,
    ?ordering=-created_at | price | -price | name. По 8 изделий на страницу."""

    permission_classes = [permissions.AllowAny]
    pagination_class = ProductPagination
    filter_backends = [LowercaseSearchFilter, filters.OrderingFilter]
    search_fields = ["search_text"]
    ordering_fields = ["created_at", "price", "name"]
    ordering = ["-created_at", "-pk"]

    def get_queryset(self):
        products = Product.objects.filter(is_active=True).select_related(
            "master", "category", "material"
        )
        params = self.request.query_params
        if params.get("category"):
            products = products.filter(category__slug=params["category"])
        if params.get("master", "").isdigit():
            products = products.filter(master_id=params["master"])
        if params.get("material", "").isdigit():
            products = products.filter(material_id=params["material"])
        if params.get("in_stock") in ("1", "true"):
            products = products.filter(stock__gt=0)
        return products

    def get_serializer_class(self):
        return ProductDetailSerializer if self.action == "retrieve" else ProductSerializer


class CategoryList(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class MaterialList(generics.ListAPIView):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class MasterList(generics.ListAPIView):
    queryset = Master.objects.all()
    serializer_class = MasterSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("categories/", CategoryList.as_view(), name="categories"),
    path("materials/", MaterialList.as_view(), name="materials"),
    path("masters/", MasterList.as_view(), name="masters"),
    path("", include(router.urls)),
]
