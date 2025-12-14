from django.db import models
from django.contrib.auth.models import User
import os
import uuid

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
    scheduled_time = models.DateTimeField(null=True, blank=True)


    sent_to_telegram = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Option(models.Model):
    task = models.ForeignKey(Task, related_name="options", on_delete=models.CASCADE)
    text = models.CharField(max_length=255)
    correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.text} ({'correct' if self.correct else 'wrong'})"

def avatar_upload_to(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}" 
    return os.path.join("avatars", filename)

class UserStats(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="stats")
    total_points = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    wrong_answers = models.IntegerField(default=0)

    last_daily_bonus = models.DateField(null=True, blank=True)

    def get_accuracy(self):
        total = self.correct_answers + self.wrong_answers
        if total > 0:
            return round((self.correct_answers / total) * 100, 2)
        return 0.0
    
    @property
    def success_rate(self):
        return self.get_accuracy()

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to=avatar_upload_to, blank=True, null=True)
    telegram_id = models.CharField(max_length=32, null=True, blank=True)
 

    def __str__(self):
        return f"{self.user.username} profile"
