# admin.py
from django.contrib import admin
from .models import Drug, DrugManufacturer, Strength

# Simple registration
admin.site.register(Drug)
admin.site.register(DrugManufacturer)
admin.site.register(Strength)