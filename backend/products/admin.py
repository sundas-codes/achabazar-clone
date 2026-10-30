from django.contrib import admin

# Register your models here.
from .models import Category,Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "is_featured")
    list_filter = ("parent", "is_featured")
    search_fields = ("name",)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "is_featured")
    search_fields = ("name",)
    list_filter = ("category", "is_featured")