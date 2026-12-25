from django import forms
from django.utils import timezone

from .models import Destination, RideRequest


class RideRequestForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ["destination", "date", "slot"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["destination"].queryset = Destination.objects.filter(is_active=True)
        #self.fields["date"].widget.attrs["min"] = timezone.localdate().isoformat()
    def clean_date(self):
        value = self.cleaned_data["date"]
        if value < timezone.localdate():
            raise forms.ValidationError("The date can't be in the past.")
        return value