from decimal import Decimal

from django import forms

from accounts.forms import BootstrapFormMixin
from catalog.models import Product


class ProductForm(BootstrapFormMixin, forms.ModelForm):
    price = forms.DecimalField(
        label="Цена, ₽", min_value=Decimal("0.01"), max_digits=10, decimal_places=2
    )

    class Meta:
        model = Product
        fields = (
            "name", "category", "material", "description",
            "price", "stock", "image", "is_active",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}