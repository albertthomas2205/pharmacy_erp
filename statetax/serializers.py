from rest_framework import serializers
from .models import StateTaxCategoryForRate,Store,Supplier

class StateTaxCategoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    hsn_code = serializers.CharField(source="hsn.code", read_only=True)
    

    class Meta:
        model = StateTaxCategoryForRate
        fields = [
            'id', 'state', 'state_name',
            'hsn', 'hsn_code', 
            'from_range', 'to_range', 'gst', 'igst',
            'created_by', 'created_date',
            'modified_by', 'modified_date',
            'is_updated'
        ]
        read_only_fields = ['id', 'state_name', 'hsn_code',  'created_date', 'modified_date']


class StateTaxCategoryDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = StateTaxCategoryForRate
        fields = '__all__'

class StoreListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations with related names"""
    city_code = serializers.CharField(source='city.city_code', read_only=True)
    state_name = serializers.CharField(source='state.state_name', read_only=True)
    currency_code = serializers.CharField(source='currency.currency_code', read_only=True)
    transport_type = serializers.CharField(source='transport.transport_type', read_only=True)
    store_cluster_name=serializers.CharField(source='store_cluster.name',read_only=True)

    class Meta:
        model = Store
        fields = [
            'id', 'store_code', 'store_name', 'dealer_type', 'gst_number',
            'address1', 'address2', 'address3', 'city', 'city_code',
            'state', 'state_name', 'pincode', 'phone', 'fax', 'abbreviation',
            'dl_number', 'cst_number', 'tin_number', 'is_warehouse',
            'warehouse_code', 'rate_category', 'dshopaid_license_number',
            'rate_type', 'transferout_export', 'transport', 'transport_type',
            'distance_km', 'store_cluster','store_cluster_name,', 'currency', 'currency_code',
            'alternate_store_code', 'tan_number', 'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'city_code', 'state_name', 'currency_code', 'transport_type']



class StoreDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Store
        fields = '__all__'


class SupplierListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations with related names"""
    state_name = serializers.CharField(source='state.state_name', read_only=True)
    area_name = serializers.CharField(source='area.name', read_only=True)
    transport_type = serializers.CharField(source='transport.transport_type', read_only=True)
    currency_code = serializers.CharField(source='currency.currency_code', read_only=True)
    supplier_category_name = serializers.CharField(source='supplier_category.name', read_only=True)

    class Meta:
        model = Supplier
        fields = [
            'id', 'supplier_code', 'supplier_name', 'dealer_type', 'gst_number', 'aadhar_number',
            'address1', 'address2', 'address3',
            'transport', 'transport_type',
            'state', 'state_name', 'area', 'area_name', 'pincode',
            'telephone', 'mobile_no', 'email',
            'pan_number', 'tan_number', 'cst_number', 'dl_number', 'dl_number1',
            'supplier_type', 'tin', 'vat_dealer_type', 'payment_mode',
            'account_type', 'product_type',
            'compute_product_disc', 'compute_overall_disc', 'calculate_tax_for_free',
            'return_mode', 'less', 'return_adjustment', 'expiry_damage_less',
            'contact_person1', 'contact_person1_phone',
            'contact_person2', 'contact_person2_phone',
            'supplier_category', 'supplier_category_name',
            'item_cost_with_other_cost', 'allow_sms', 'payment_at',
            'po_approval_required', 'currency', 'currency_code',
            'sales_rep_mobile_no', 'distance_km',
            'web_order_enabled', 'due_date_as_cheque_date',
            'enable_for_tcs', 'enable_for_tds', 'inhouse_expiry_consider_free_as_salable',
            'is_updated', 'created_at'
        ]
        read_only_fields = [
            'id', 'state_name', 'area_name', 'transport_type', 'currency_code', 'supplier_category_name'
        ]


class SupplierDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    class Meta:
        model = Supplier
        fields = '__all__'