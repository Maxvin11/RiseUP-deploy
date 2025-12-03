from django.db import models
from django.contrib.auth.models import User

class Task(models.Model):
    TASK_TYPES = (
        ('short', 'Short Answer'),
        ('mcq', 'Multiple Choice'),
        ('checkbox', 'Checkbox'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=TASK_TYPES)
    category = models.CharField(max_length=100, blank=True, null=True)
    correct_short = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Option(models.Model):
    task = models.ForeignKey(Task, related_name="options", on_delete=models.CASCADE)
    text = models.CharField(max_length=255)
    correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.text} ({'correct' if self.correct else 'wrong'})"
