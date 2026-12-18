from django.contrib.auth.models import User
from django.db import models

from surveys.models import Survey


class SurveyResponse(models.Model):
    """Stores a normal user's submitted answers and automatic GPS location."""

    survey = models.ForeignKey(
        Survey,
        on_delete=models.CASCADE,
        related_name="responses",
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="survey_responses",
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    answers = models.JSONField(default=dict)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return f"{self.survey.title} - {username} ({self.submitted_at:%Y-%m-%d %H:%M})"
