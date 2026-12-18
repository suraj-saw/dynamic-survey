from django.contrib.auth.models import User
from django.db import models


class Survey(models.Model):
    """Represents a dynamic survey created by an admin user."""

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_surveys",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Question(models.Model):
    """Represents a single question belonging to a Survey."""

    TYPE_TEXT = "text"
    TYPE_NUMBER = "number"
    TYPE_DROPDOWN = "dropdown"
    TYPE_RADIO = "radio"
    TYPE_MATRIX = "matrix"

    QUESTION_TYPES = [
        (TYPE_TEXT, "Text"),
        (TYPE_NUMBER, "Number"),
        (TYPE_DROPDOWN, "Dropdown"),
        (TYPE_RADIO, "Radio"),
        (TYPE_MATRIX, "Matrix"),
    ]

    survey = models.ForeignKey(
        Survey,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    label = models.CharField(max_length=500)
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES)
    required = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=1)
    options = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.survey.title} - Q{self.order}: {self.label}"
