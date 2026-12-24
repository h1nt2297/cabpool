from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("CabPool details", {"fields": ("phone", "hostel", "joining_year")}),
    )
    list_display = ["email", "username", "phone", "hostel", "joining_year", "is_staff"]