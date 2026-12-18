from django import forms

from accounts.forms import BootstrapFormMixin

MAX_PERIOD_DAYS = 366


class ReportForm(BootstrapFormMixin, forms.Form):
    date_from = forms.DateField(
        label="С", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
    )
    date_to = forms.DateField(
        label="По", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
    )

    def clean(self):
        cleaned = super().clean()
        date_from = cleaned.get("date_from")
        date_to = cleaned.get("date_to")
        if date_from and date_to:
            if date_from > date_to:
                raise forms.ValidationError("Дата «С» не может быть позже даты «По».")
            if (date_to - date_from).days > MAX_PERIOD_DAYS:
                raise forms.ValidationError("Период не может быть больше года.")
        return cleaned