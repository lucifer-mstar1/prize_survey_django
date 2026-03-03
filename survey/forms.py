import re
from django import forms
from django.core.exceptions import ValidationError

def normalize_phone(raw: str) -> str:
    if not raw:
        return ""
    s = raw.strip()
    s = re.sub(r"[\s\-\(\)]", "", s)
    if s.startswith("00"):
        s = "+" + s[2:]
    if not s.startswith("+"):
        if s.startswith("998"):
            s = "+" + s
        elif s.isdigit() and len(s) == 9:
            s = "+998" + s
        else:
            s = "+" + s
    return s

class JoinForm(forms.Form):
    full_name = forms.CharField(max_length=80)
    surname = forms.CharField(max_length=80)
    phone = forms.CharField(max_length=32)
    age = forms.IntegerField(min_value=10, max_value=65)
    consent_phone = forms.BooleanField(required=True)
    consent_public = forms.BooleanField(required=True)
    consent_photo = forms.BooleanField(required=True)

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if len(phone) < 10:
            raise ValidationError("Invalid phone number.")
        return phone

class SurveyForm(forms.Form):
    hours = forms.IntegerField(min_value=0, max_value=10)
    platforms = forms.MultipleChoiceField(
        choices=[
            ("tiktok","TikTok"),
            ("instagram","Instagram"),
            ("telegram","Telegram"),
            ("youtube","YouTube"),
            ("x","X"),
            ("other","Other"),
        ],
        required=True,
        widget=forms.CheckboxSelectMultiple
    )
    mood = forms.ChoiceField(
        choices=[("great","😀"),("good","🙂"),("neutral","😐"),("bad","😕"),("sad","😟")],
        required=True
    )
    productivity = forms.ChoiceField(
        choices=[("1","1"),("2","2"),("3","3"),("4","4"),("5","5")],
        required=True
    )
    suggestion = forms.CharField(required=False, max_length=300, widget=forms.Textarea(attrs={"rows":2}))
