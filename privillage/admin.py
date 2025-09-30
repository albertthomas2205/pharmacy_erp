from django.contrib import admin
from .models import RoleModulePrivilege, RoleFunctionalityPrivilege, RoleSubModulePrivilege

admin.site.register(RoleModulePrivilege)
admin.site.register(RoleFunctionalityPrivilege)
admin.site.register(RoleSubModulePrivilege)