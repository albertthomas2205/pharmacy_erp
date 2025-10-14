from rest_framework import serializers
from .models import Employee,SalesRep,Doctor,ScheduleType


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
            'is_updated', 'created_at','alternate_code','aadhar_number'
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


class ScheduleTypeListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    doctor_name = serializers.CharField(source="doctor.doctor_name", read_only=True)
    doctor_address = serializers.SerializerMethodField()
    doctor_mobile_number = serializers.SerializerMethodField()

    class Meta:
        model = ScheduleType
        fields = [
            'id', 'schedule_code', 'description', 'abbreviation', 'color', 'prescription_alert',
            'patient_name', 'patient_address', 'patient_mobile_number',
            'doctor', 'doctor_name', 'doctor_address', 'doctor_mobile_number',
            'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'doctor_name', 'doctor_address', 'doctor_mobile_number']

    def get_doctor_address(self, obj):
        # Use the override field if set, otherwise get from Doctor model
        if obj.doctor_address:
            return obj.doctor_address
        return " ".join(filter(None, [obj.doctor.caddress1, obj.doctor.caddress2, obj.doctor.caddress3]))

    def get_doctor_mobile_number(self, obj):
        # Use the override field if set, otherwise get from Doctor model
        return obj.doctor_mobile_number or obj.doctor.cmobile_number


class ScheduleTypeDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = ScheduleType
        fields = '__all__'