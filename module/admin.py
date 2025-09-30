from django.contrib import admin
from .models import Module, SubModule, Functionality

admin.site.register(Module)
admin.site.register(SubModule)
admin.site.register(Functionality)