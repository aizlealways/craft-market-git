from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .forms import ProductFilterForm
from .models import Product

PAGE_SIZE = 12

SORT_ORDER = {
    "new": ("-created_at", "-pk"),
    "price_asc": ("price", "pk"),
    "price_desc": ("-price", "pk"),
    "name": ("name", "pk"),
}


def product_list(request):
    form = ProductFilterForm(request.GET)
    products = Product.objects.filter(is_active=True).select_related(
        "master", "category", "material"
    )
    sort = "new"

    if form.is_valid():
        data = form.cleaned_data
        if data["q"]:
            products = products.filter(search_text__contains=data["q"].strip().lower())
        if data["category"]:
            products = products.filter(category=data["category"])
        if data["master"]:
            products = products.filter(master=data["master"])
        if data["material"]:
            products = products.filter(material=data["material"])
        if data["in_stock"]:
            products = products.filter(stock__gt=0)
        sort = data["sort"] or "new"

    products = products.order_by(*SORT_ORDER[sort])
    page_obj = Paginator(products, PAGE_SIZE).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)
    context = {
        "form": form,
        "page_obj": page_obj,
        "querystring": params.urlencode(),
    }
    return render(request, "catalog/product_list.html", context)


def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related("master", "category", "material"),
        pk=pk,
        is_active=True,
    )
    return render(request, "catalog/product_detail.html", {"product": product})