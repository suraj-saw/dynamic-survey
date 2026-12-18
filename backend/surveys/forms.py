from django import forms
from .models import Survey


class SurveyForm(forms.ModelForm):
    """Form for admins to create or update a Survey."""

    class Meta:
        model = Survey
        fields = ["title", "description", "active"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. O-D Survey at Outer Cordon Locations"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional survey instructions or notes"}),
        }
