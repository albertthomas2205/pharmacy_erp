from rest_framework import serializers
from .models import Division,Customer


class DivisionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing Divisions"""

    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    cp_city_name = serializers.CharField(source="cp_city.city_name", read_only=True)
    cp_state_name = serializers.CharField(source="cp_state.state_name", read_only=True)
    cp_designation_name = serializers.CharField(source="cp_designation.designation_name", read_only=True)
    sales_rep_name = serializers.CharField(source="division_sales_rep.salesman_name", read_only=True)
    sales_rep_contact_no = serializers.CharField(source="division_sales_rep.mobile_number", read_only=True)


    class Meta:
        model = Division
        fields = [
            'id', 'division_code', 'division_name', 'abbreviation',
            'mfr_code', 'telephone', 'fax', 'email',
            'address1', 'address2', 'address3',
            'city', 'city_name', 'state', 'state_name',
            'pincode', 'contact_person', 'cp_designation', 'cp_designation_name',
            'cp_telephone', 'cp_mobile_no', 'cp_email',
            'cp_city', 'cp_city_name', 'cp_state', 'cp_state_name',
            'stock_to_sale_ratio', 'direct_stockist',
            'division_sales_rep', 'sales_rep_name', 'sales_rep_contact_no',
            'is_updated', 'created_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'city_name', 'state_name',
            'cp_city_name', 'cp_state_name', 'cp_designation_name', 'sales_rep_name','sales_rep_contact_no'
        ]


class DivisionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Division
        fields = '__all__'

class CustomerDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'


class CustomerListSerializer(serializers.ModelSerializer):
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    country_name=serializers.CharField(source="country.country_name",read_only=True)
    company_name=serializers.CharField(source="company.company_name",read_only=True)
    area_code=serializers.CharField(source="area.area_code",read_only=True)
    transport_type=serializers.CharField(source="transport.transport_type",read_only=True)
    doctor_name=serializers.CharField(source="doctor.doctor_name",read_only=True)
    # delivery_type = DeliveryTypeSerializer(read_only=True)
    # customer_category = CustomerCategorySerializer(read_only=True)

    class Meta:
        model = Customer
        fields = [
            'id', 'code', 'name', 'dealer_type', 'customer_type', 'sex', 'date_of_birth', 'anniversary_date', 'age',
            'address1', 'address2', 'address3', 'pincode',
            'city','city_name', 'state','state_name', 'country','country_name' ,'area','area_code',
            'telephone_res', 'telephone_off', 'mobile_number', 'fax', 'email', 'whatsapp_number',
            'gst_number', 'unique_identification_number', 'pan_number', 'tan_number', 'vat_dealer_type',
            'company','company_name', 'transport', 'doctor', 'delivery_type', 'customer_category',
            'allow_credit', 'credit_limit', 'payment_mode', 'rate_category', 'rate_type',
            'max_no_of_bill_allowed', 'max_purchase_per_month', 'sales_return_discount_percentage',
            'reverse_overdue_bill_discount', 'cheque_postdate_limit',
            'is_quotation_available', 'customer_loyalty_account_type', 'loyalty_id',
            'allow_for_billing', 'print_outstanding_in_bill', 'reminder_required', 'disc_allow_sms',
            'bill_delivery_mode', 'enable_for_tcs', 'enable_for_tds', 'compute_points_in_billing',
            'is_updated',
            'contact_person', 'contact_person2', 'dis', 'last_admission_number', 'last_discharge_datetime',
            'alt_code123', 'default_product', 'patient_name', 'maximum_line_in_single_bill',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
