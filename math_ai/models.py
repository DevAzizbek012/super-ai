from django.db import models
from django.contrib.auth.models import User

class ChatHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_histories')
    category = models.CharField(max_length=20, choices=[
        ('math', 'Matematika'),
        ('english', 'English'),
        ('coding', 'Coding'),
        ('art', 'San\'at'),
        ('chat', 'Suhbat'),
    ])
    problem_text = models.TextField()
    solution_text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.category} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class Subscription(models.Model):
    PLAN_CHOICES = [
        ('pro_low', 'Pro (Low)'),
        ('pro_high', 'Pro (High)'),
        ('premium', 'Premium'),
    ]
    DURATION_CHOICES = [
        ('1month', '1 Month'),
        ('1year', '1 Year'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES)
    duration = models.CharField(max_length=10, choices=DURATION_CHOICES)
    start_date = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.plan_type} ({self.duration})"
