from rest_framework import serializers
from .models import Drug, DrugManufacturer, Strength

class DrugListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Drug
        fields = [
            'id',
            'drug_code',
            'drug_name',
            'pregnancy',
            'lactation',
            'lab',
            'food',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DrugUpsertSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Drug
        fields = [
            'drug_code',
            'drug_name',
            'pregnancy',
            'lactation',
            'lab',
            'food',
            'is_updated',
        ]

class DrugManufacturerListSerializer(serializers.ModelSerializer):

    class Meta:
        model = DrugManufacturer
        fields = [
            'id',
            'drug_mfr_code',
            'drug_mfr_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DrugManufacturerUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = DrugManufacturer
        fields = [
            'drug_mfr_code',
            'drug_mfr_name',
            'is_updated',
        ]

class StrengthListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Strength
        fields = [
            'id',
            'strength_code',
            'strength',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class StrengthUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Strength
        fields = [
            'strength_code',
            'strength',
            'is_updated',
        ]