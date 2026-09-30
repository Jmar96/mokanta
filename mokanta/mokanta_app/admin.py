# mokanta_app/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "date_registered", "last_login_date", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Mokanta", {"fields": ("date_registered", "last_login_date")}),
    )