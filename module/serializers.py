from rest_framework import serializers
from .models import Module,SubModule,Functionality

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
        fields = '__all__'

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