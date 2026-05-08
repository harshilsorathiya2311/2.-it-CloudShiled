from django.contrib.auth.models import User
from django.db import models

class File(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='secure_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_malicious = models.BooleanField(default=False)

class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)