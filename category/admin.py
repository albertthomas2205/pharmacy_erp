# admin.py
from django.contrib import admin
from .models import Department, Class

# Simple registration
admin.site.register(Department)
admin.site.register(Class)