from rest_framework import serializers
from .models import Class, Department,SubClass

class DepartmentListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = [
            'id',
            'category_code',
            'description',
            'classification',
            'allow_billing',
            'allow_stock_adj',
            'series_name',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'is_active']

class DepartmentUpsertSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Department
        fields = [
            'category_code',
            'description',
            'classification',
            'allow_billing',
            'allow_stock_adj',
            'series_name',
        ]

class ClassListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Class
        fields = [
            'id',
            'sub_category_code',
            'description',
            'category',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'is_active']

class ClassUpsertSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Class
        fields = [
            'sub_category_code',
            'description',
            'category',
        ]


class SubClassListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    department_name = serializers.CharField(source="department.description", read_only=True)
    class_name = serializers.CharField(source="class_field.description", read_only=True)

    class Meta:
        model = SubClass
        fields = ['id', 'sub_class_code','description','department','department_name','class_field','class_name','is_updated','created_at' ]
        read_only_fields = [
            'id', 'created_at', 'department_name', 'class_name'
        ]


class SubClassDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = SubClass
        fields = '__all__'
