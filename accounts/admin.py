from django.contrib import admin
from .models import Role,CustomUser
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')  # Columns in list view
    list_filter = ('is_active',)                         # Sidebar filters
    search_fields = ('name', 'description')             # Search box
    ordering = ('-created_at',)                         # Default ordering
    readonly_fields = ('created_at',)                   # Make fields read-only


admin.site.register(CustomUser)
