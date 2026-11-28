from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ("username", "email", "is_staff", "role")
    list_filter = ("is_staff", "profile__role")

    @admin.display(description="Role")
    def role(self, obj):
        if obj.is_staff:
            return "Admin"
        profile = getattr(obj, "profile", None)
        return profile.get_role_display() if profile else "Customer"


admin.site.unregister(User)
admin.site.register(User, UserAdmin)