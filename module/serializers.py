from rest_framework import serializers
from .models import Module,SubModule,Functionality,FunctionDefinition,FunctionalityFunctionDefinition

class ModuleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    class Meta:
        model = Module
        fields = ['id', 'name', 'description', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class ModuleDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    class Meta:
        model = Module
        fields = '__all__'


class SubModuleListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    module_name = serializers.CharField(source="module.name", read_only=True)

    class Meta:
        model = SubModule
        fields = ['id', 'name', 'description', 'is_active', 'created_at', 'module', 'module_name']
        read_only_fields = ['id', 'created_at', 'module_name']


class SubModuleDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = SubModule
        fields = ['id', 'name', 'description', 'is_active', 'created_at', 'module']

class FunctionalityListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    submodule_name = serializers.CharField(source="submodule.name", read_only=True)
    module_name = serializers.CharField(source="submodule.module.name", read_only=True)

    class Meta:
        model = Functionality
        fields = ['id', 'name','description','is_active','created_at','submodule','submodule_name','module_name',]
        read_only_fields = ['id', 'created_at', 'submodule_name', 'module_name']


class FunctionalityDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Functionality
        fields = '__all__'



class SubModuleListSerializer1(serializers.ModelSerializer):
    api_routes = serializers.SerializerMethodField()

    class Meta:
        model = SubModule
        fields = [
            "id",
            "name",
            "description",
            "content_type",
            "function_name",
            "api_routes",
            "is_active",
            "created_at"
        ]

    def get_api_routes(self, obj):
        return {
            "get_all": obj.list_url,
            "get_by_id": obj.detail_url,
            "create": obj.create_url,
            "update": obj.edit_url,
            "delete": obj.delete_url,
        }
    
class FunctionDefinitionSerializer(serializers.ModelSerializer):
    submodule_name = serializers.CharField(source="submodule.name", read_only=True)

    class Meta:
        model = FunctionDefinition
        fields = [
            "id",
            "submodule",       # FK ID
            "submodule_name",  # Readable name
            "label",
            "input_name",
            "input_type",
            "is_required",
            "placeholder",
            'options_api',
            'values',
            'detail_api',
            'mapping'
        ]

class FunctionalityFunctionDefinitionSerializer(serializers.ModelSerializer):
    functionality_name = serializers.CharField(source="functionality.name", read_only=True)

    class Meta:
        model = FunctionalityFunctionDefinition
        fields = [
            "id",
            "functionality",       # FK ID
            "functionality_name",  # Readable name
            "label",
            "input_name",
            "input_type",
            "is_required",
            "placeholder",
            'options_api',
            'values',
            'detail_api',
            'mapping'
        ]


class FunctionalityListSerializer1(serializers.ModelSerializer):
    submodule_name = serializers.CharField(source='submodule.name', read_only=True)
    module_name = serializers.CharField(source='submodule.module.name', read_only=True)
    
    api_routes = serializers.SerializerMethodField()

    class Meta:
        model = Functionality
        fields = [
            'id', 'name', 'description', 'is_active', 'created_at',
            'submodule', 'submodule_name', 'module_name',
            'function_name', 'api_routes'
        ]

    def get_api_routes(self, obj):
        """
        Group all route URLs in one dictionary, like in your SubModule response.
        """
        return {
            "get_all": obj.list_url,
            "get_by_id": obj.detail_url,
            "create": obj.create_url,
            "update": obj.edit_url,
            "delete": obj.delete_url,
        }