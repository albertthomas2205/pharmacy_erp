from rest_framework import serializers
from .models import Employee,SalesRep,Doctor


class EmployeeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    designation_name = serializers.CharField(source="designation.designation_name", read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_code', 'employee_name', 'prefix_code',
            'designation', 'designation_name',
            'address1', 'address2', 'address3',
            'city', 'city_name', 'state', 'state_name',
            'pincode', 'phone_no', 'cell_no',
            'email', 'unique_identification_number',
            'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name', 'state_name', 'designation_name']


class EmployeeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Employee
        fields = '__all__'


class SalesRepListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""

    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    store_cluster_name = serializers.CharField(source="store_cluster.name", read_only=True)

    class Meta:
        model = SalesRep
        fields = [
            'id', 'salesman_code', 'salesman_name', 'abbreviation',
            'telephone', 'mobile_number', 'email',
            'city', 'city_name', 'state', 'state_name',
            'store_cluster', 'store_cluster_name',
            'billed_eligibility', 'billed_commission',
            'delivery_eligibility', 'salesrep_type',
            'allow_sms', 'enable_cash_pickup',
            'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name', 'state_name', 'store_cluster_name']


class SalesRepDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = SalesRep
        fields = '__all__'


class DoctorListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)

    class Meta:
        model = Doctor
        fields = [
            'id', 'doctor_code', 'doctor_name',
            'caddress1', 'caddress2', 'caddress3',
            'cpincode', 'city', 'city_name',
            'clandline_number', 'cmobile_number',
            'license_no', 'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'city_name']


class DoctorDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Doctor
        fields = '__all__'