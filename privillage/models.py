from django.db import models
from accounts.models import Role
from module.models import Module,SubModule,Functionality

class RoleModulePrivilege(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="module_privileges")
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="role_privileges")

    
    can_view = models.BooleanField(default=False)
    can_add = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['role', 'module']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.role.name} → {self.module.name} Privileges"

class RoleSubModulePrivilege(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="submodule_privileges")
    submodule = models.ForeignKey(SubModule, on_delete=models.CASCADE, related_name="role_privileges")
    can_view = models.BooleanField(default=False)
    can_add = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['role', 'submodule']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.role.name} → {self.submodule.module.name} → {self.submodule.name} Privileges"
    

class RoleFunctionalityPrivilege(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="functionality_privileges")
    functionality = models.ForeignKey(Functionality, on_delete=models.CASCADE, related_name="role_privileges")

    # Privilege fields
    can_view = models.BooleanField(default=False)
    can_add = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        
        indexes = [
            models.Index(fields=['role', 'functionality']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return ( f"{self.role.name} → " f"{self.functionality.submodule.module.name} → " f"{self.functionality.submodule.name} → "f"{self.functionality.name} Privileges" )
    


