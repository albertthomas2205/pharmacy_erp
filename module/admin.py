from django.contrib import admin
from .models import Module, SubModule, Functionality,FunctionDefinition,FunctionalityFunctionDefinition

admin.site.register(Module)
admin.site.register(SubModule)
admin.site.register(Functionality)
admin.site.register(FunctionDefinition)
admin.site.register(FunctionalityFunctionDefinition)