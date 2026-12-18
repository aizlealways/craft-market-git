from django import forms

from accounts.forms import BootstrapFormMixin

from .models import Order


class CheckoutForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "phone", "address", "comment")
        widgets = {"comment": forms.Textarea(attrs={"rows": 3})}