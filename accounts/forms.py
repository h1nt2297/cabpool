from django import forms
from .models import User


class OnboardingForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["phone", "hostel"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = True
        self.fields["hostel"].required = True

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        phone = phone.replace(" ","")
        if len(phone)!=10 or not phone.isdigit():
            raise forms.ValidationError("A phone number must be of 10 digits.")

        # your logic: remove spaces, check it's exactly 10 digits,
        # otherwise raise forms.ValidationError("...")
        return phone
