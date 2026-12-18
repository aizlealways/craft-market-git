from django.urls import include, path
from rest_framework import mixins, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter

from accounts.permissions import IsMaster
from catalog.models import Product
from orders.models import OrderItem
from orders.services import OrderError, change_item_status

from .serializers import ItemStatusSerializer, WorkshopItemSerializer, WorkshopProductSerializer


class WorkshopProductViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Изделия мастера, включая снятые с продажи. Чужое изделие — 404."""

    permission_classes = [IsMaster]
    serializer_class = WorkshopProductSerializer
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    pagination_class = None
    http_method_names = ["get", "post", "patch"]

    def get_queryset(self):
        return Product.objects.filter(master=self.request.master).select_related(
            "category", "material"
        )

    def perform_create(self, serializer):
        serializer.save(master=self.request.master)


class WorkshopItemViewSet(viewsets.ReadOnlyModelViewSet):
    """Позиции заказов с изделиями мастера (бизнес-правило Д12: мастер ведёт свои позиции)."""

    permission_classes = [IsMaster]
    serializer_class = WorkshopItemSerializer
    pagination_class = None

    def get_queryset(self):
        items = OrderItem.objects.filter(product__master=self.request.master).select_related("order")
        status_filter = self.request.query_params.get("status")
        if status_filter:
            items = items.filter(status=status_filter)
        return items.order_by("-order__created_at", "pk")

    @action(detail=True, methods=["post"])
    def status(self, request, pk=None):
        item = self.get_object()
        data = ItemStatusSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            item = change_item_status(item, data.validated_data["status"])
        except OrderError as error:
            raise serializers.ValidationError({"status": [str(error)]})
        return Response(self.get_serializer(item).data)


router = DefaultRouter()
router.register("products", WorkshopProductViewSet, basename="workshop-product")
router.register("items", WorkshopItemViewSet, basename="workshop-item")

urlpatterns = [path("", include(router.urls))]
