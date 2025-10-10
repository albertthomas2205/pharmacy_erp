from rest_framework import serializers
from .models import Company,Transport,Manufacturer

class CompanyListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)

    class Meta:
        model = Company
        fields = [
            'id', 'company_code', 'company_name', 'abbreviation',
            'address1', 'address2', 'address3',
            'city', 'city_name', 'state', 'state_name',
            'pincode', 'contact_person', 'telephone', 'email', 'company_url',
            'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name', 'state_name']

class CompanyDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Company
        fields = '__all__'


class TransportListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)

    class Meta:
        model = Transport
        fields = ['id', 'transporter_id','contact_person','transport_type','address1',
            'address2','city','city_name','pincode','phone','mobile','is_updated',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name']


class TransportDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Transport
        fields = '__all__'


class ManufacturerListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)

    class Meta:
        model = Manufacturer
        fields = [
            'id', 'mfr_code', 'mfr_name', 'abbreviation',
            'address1', 'address2', 'address3',
            'city', 'city_name', 'state', 'state_name',
            'pincode', 'contact_person', 'contact_person1',
            'phone', 'fax', 'email', 'cst_no', 'tin_no',
            'print_format', 'st', 'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name', 'state_name']


class ManufacturerDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Manufacturer
        fields = '__all__'
