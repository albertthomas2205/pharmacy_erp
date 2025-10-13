from rest_framework import serializers
from .models import RoleModulePrivilege,RoleSubModulePrivilege,RoleFunctionalityPrivilege
from accounts.models import Role
from module.models import Module,SubModule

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
    submodule=serializers.CharField(source="functionality.module.id",read_only=True)
    submodule_name = serializers.CharField(source="functionality.submodule.name", read_only=True)
    functionality_name = serializers.CharField(source="functionality.name", read_only=True)

    class Meta:
        model = RoleFunctionalityPrivilege
        fields = [
            "id", "role", "role_name", "functionality", "functionality_name",'submodule',
            "submodule_name", "module_name",
            "can_view", "can_add", "can_edit", "can_delete", "created_at"
        ]
        read_only_fields = ["id", "created_at", "role_name", "module_name", "submodule_name", "functionality_name"]


class RoleFunctionalityPrivilegeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update functionality privilege records"""

    class Meta:
        model = RoleFunctionalityPrivilege
        fields = "__all__"



class RoleSubModulePrivilegeFormattedSerializer(serializers.ModelSerializer):
    """Serializer to format Role-SubModule privileges in nested format"""
    name = serializers.CharField(source="submodule.name", read_only=True)
    privileges = serializers.SerializerMethodField()
    form_schema = serializers.SerializerMethodField()
    api_routes = serializers.SerializerMethodField()

    class Meta:
        model = RoleSubModulePrivilege
        fields = ["id", "name", "privileges", "form_schema", "api_routes"]

    def get_privileges(self, obj):
        return {
            "can_view": obj.can_view,
            "can_add": obj.can_add,
            "can_edit": obj.can_edit,
            "can_delete": obj.can_delete,
        }

    def get_form_schema(self, obj):
        # Example schema based on submodule fields
        return [
            {"name": "name", "type": "string", "label": "Name", "required": True},
            {"name": "description", "type": "string", "label": "Description", "required": False},
            {"name": "is_active", "type": "boolean", "label": "Active", "required": False},
        ]

    def get_api_routes(self, obj):
        base = obj.submodule.name.lower().replace(" ", "_")
        return {
            "get_all": f"/submodules/list/",
            "get_by_id": f"/submodules/edit/{obj.submodule.id}/",
            "create": f"/submodules/create/",
            "update": f"/submodules/edit/{obj.submodule.id}/",
            "delete": f"/submodules/deactivate/{obj.submodule.id}/"
        }



class RoleSubModulePrivilegeSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)
    module_name = serializers.CharField(source="submodule.module.name", read_only=True)
    submodule_name = serializers.CharField(source="submodule.name", read_only=True)

    class Meta:
        model = RoleSubModulePrivilege
        fields = [
            "id",
            "role",           # FK ID
            "role_name",      # Readable name
            "submodule",      # FK ID
            "module_name",    # From SubModule → Module
            "submodule_name", # From SubModule
            "can_view",
            "can_add",
            "can_edit",
            "can_delete",
            "created_at",
        ]