from rest_framework import serializers
from .models import Module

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