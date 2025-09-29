from rest_framework import serializers
from .models import Class, Department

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
            'category_name',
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
