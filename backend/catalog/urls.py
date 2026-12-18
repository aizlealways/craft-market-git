from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.product_list, name="list"),
    path("product/<int:pk>/", views.product_detail, name="detail"),
]