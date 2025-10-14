from rest_framework import serializers
from .models import CustomerBank,UserBank

class CustomerBankListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    supplier_name = serializers.CharField(source="supplier.supplier_name", read_only=True)
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)

    class Meta:
        model = CustomerBank
        fields = ['id','supplier', 'supplier_name', 'bank_code', 'bank_name', 'abbreviation','telephone', 'email',
                  'address1', 'address2', 'address3', 'city', 'city_name','state', 'state_name','pincode', 'ifsc_code','account_no'
                  'is_updated', 'created_at']
        read_only_fields = ['id', 'created_at', 'supplier_name', 'city_name', 'state_name']


class CustomerBankDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    
    class Meta:
        model = CustomerBank
        fields = '__all__'



class UserBankListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    user_name = serializers.CharField(source="user.username", read_only=True)
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)

    class Meta:
        model = UserBank
        fields = [
            'id', 'user', 'user_name', 'bank_code', 'bank_name', 'abbreviation',
            'telephone', 'email', 'account_no',
            'address1', 'address2', 'address3',
            'city', 'city_name', 'state', 'state_name',
            'pincode', 'old_code', 'cheque_template','ifsc_code',
            'eligible_for_cash_pickup', 'is_updated', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'user_name', 'city_name', 'state_name']


class UserBankDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""
    
    class Meta:
        model = UserBank
        fields = '__all__'
