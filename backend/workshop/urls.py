from django.urls import path

from . import views

app_name = "workshop"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("products/new/", views.product_create, name="product_create"),
    path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("items/", views.item_list, name="items"),
    path("items/<int:pk>/status/", views.item_status, name="item_status"),
]