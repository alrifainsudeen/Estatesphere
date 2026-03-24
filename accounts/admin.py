from django.contrib import admin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'phone', 'is_verified_user', 'is_active', 'date_joined']
    list_filter = ['role', 'is_verified_user', 'is_active']
    search_fields = ['username', 'email', 'phone']
    list_editable = ['is_verified_user']
