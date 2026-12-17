from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    name = models.CharField(max_length=100, blank=True, null=True)
    passport_number = models.CharField(max_length=10, blank=True, null=True)
    home_address = models.CharField(max_length=255, blank=True, null=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    role = models.CharField(max_length=20, choices=[('user', 'Пользователь'), ('broker', 'Брокер'), ('admin', 'Администратор')], default='user')
