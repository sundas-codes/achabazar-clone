from django.db import models

# Create your models here.
from django.conf import settings



class Profile(models.Model):
    # OneToOne = aik user ka sirf aik profile
    # CASCADE = user delete ho to uska profile bhi delete
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",   # user.profile se seedha mil jayega
    )
    phone = models.CharField(max_length=20, blank=True)
    # null/blank=True: image zaroori nahi
    image = models.ImageField(upload_to="profiles/", null=True, blank=True)

    ROLE_CHOICES = [
        ("customer", "Customer"),
        ("employee", "Employee"),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default="customer")

    
    def __str__(self):
        return f"Profile of {self.user.username}"

