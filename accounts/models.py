from django.contrib.auth.models import AbstractUser
from django.db import models

ROLE_CHOICES = [
    ('admin', 'Admin'),
    ('owner', 'Owner / Builder'),
    ('agent', 'Agent / Broker'),
    ('buyer', 'Buyer / Tenant'),
]

class CustomUser(AbstractUser):
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='buyer')
    phone = models.CharField(max_length=15, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    is_verified_user = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_owner_or_agent(self):
        return self.role in ['owner', 'agent']

    def is_admin_role(self):
        return self.role == 'admin' or self.is_staff
