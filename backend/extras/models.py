from django.db import models

# Create your models here.
class Attribute(models.Model):
    TYPE_CHOICES = [
        ("Dropdown", "Dropdown"),
        ("Radio", "Radio"),
        ("Checkbox", "Checkbox"),
    ]
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="Dropdown")
    # Comma laga kar alag alag: "Small, Medium, Large"
    values = models.CharField(max_length=500)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Coupon(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=30, unique=True)   # unique: aik code do baar nahi
    discount = models.PositiveIntegerField()               # percent, jaise 10
    min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    start_date = models.DateField()
    end_date = models.DateField()
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.code


class Campaign(models.Model):
    name = models.CharField(max_length=100)
    discount = models.PositiveIntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Slider(models.Model):
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=200, blank=True)
    link = models.CharField(max_length=200)
    image = models.ImageField(upload_to="sliders/", null=True, blank=True)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return self.title