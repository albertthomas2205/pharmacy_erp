from rest_framework import serializers
from .models import RoleModulePrivilege,RoleSubModulePrivilege,RoleFunctionalityPrivilege
from accounts.models import Role
from module.models import Module

class RoleModulePrivilegeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing privileges"""
    role_name = serializers.CharField(source="role.name", read_only=True)
    module_name = serializers.CharField(source="module.name", read_only=True)

    class Meta:
        model = RoleModulePrivilege
        fields = [
            "id", "role", "role_name", "module", "module_name",
            "can_view", "can_add", "can_edit", "can_delete", "created_at"
        ]
        read_only_fields = ["id", "created_at", "role_name", "module_name"]


class RoleModulePrivilegeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update privilege records"""

    class Meta:
        model = RoleModulePrivilege
        fields ="__all__"


class RoleSubModulePrivilegeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing submodule privileges"""
    role_name = serializers.CharField(source="role.name", read_only=True)
    module_name = serializers.CharField(source="submodule.module.name", read_only=True)
    submodule_name = serializers.CharField(source="submodule.name", read_only=True)

    class Meta:
        model = RoleSubModulePrivilege
        fields = [
            "id", "role", "role_name", "submodule", "submodule_name",
            "module_name",
            "can_view", "can_add", "can_edit", "can_delete", "created_at"
        ]
        read_only_fields = ["id", "created_at", "role_name", "submodule_name", "module_name"]


class RoleSubModulePrivilegeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update submodule privilege records"""

    class Meta:
        model = RoleSubModulePrivilege
        fields = "__all__"


class RoleFunctionalityPrivilegeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing functionality privileges"""
    role_name = serializers.CharField(source="role.name", read_only=True)
    module_name = serializers.CharField(source="functionality.submodule.module.name", read_only=True)
    submodule_name = serializers.CharField(source="functionality.submodule.name", read_only=True)
    functionality_name = serializers.CharField(source="functionality.name", read_only=True)

    class Meta:
        model = RoleFunctionalityPrivilege
        fields = [
            "id", "role", "role_name", "functionality", "functionality_name",
            "submodule_name", "module_name",
            "can_view", "can_add", "can_edit", "can_delete", "created_at"
        ]
        read_only_fields = ["id", "created_at", "role_name", "module_name", "submodule_name", "functionality_name"]


class RoleFunctionalityPrivilegeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update functionality privilege records"""

    class Meta:
        model = RoleFunctionalityPrivilege
        fields = "__all__"