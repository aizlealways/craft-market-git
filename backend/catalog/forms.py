from django import forms

from .models import Category, Master, Material


class ProductFilterForm(forms.Form):
    SORT_CHOICES = [
        ("new", "Сначала новые"),
        ("price_asc", "Сначала дешёвые"),
        ("price_desc", "Сначала дорогие"),
        ("name", "По названию"),
    ]

    q = forms.CharField(
        label="Поиск",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Поиск по названию и описанию"}),
    )
    category = forms.ModelChoiceField(
        Category.objects.all(), required=False, empty_label="Все категории", label="Категория"
    )
    master = forms.ModelChoiceField(
        Master.objects.all(), required=False, empty_label="Все мастера", label="Мастер"
    )
    material = forms.ModelChoiceField(
        Material.objects.all(), required=False, empty_label="Все материалы", label="Материал"
    )
    in_stock = forms.BooleanField(required=False, label="Только в наличии")
    sort = forms.ChoiceField(choices=SORT_CHOICES, required=False, label="Сортировка")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            field.widget.attrs["class"] = css