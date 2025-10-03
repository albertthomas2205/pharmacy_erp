from rest_framework import serializers
from .models import State,City,Area

class StateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    country_name = serializers.CharField(source="country.country_name", read_only=True)

    class Meta:
        model = State
        fields = ['id','state_code','state_name','abbreviation', 'gst_code','state_type','country',       
                  'country_name',  'is_updated', 'created_at',
        ]
        read_only_fields = ['id', 'created_at', 'country_name']


class StateDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = State
        fields = '__all__'

class CityListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    state_name = serializers.CharField(source="state.state_name", read_only=True)
    country_name = serializers.CharField(source="state.country.country_name", read_only=True)

    class Meta:
        model = City
        fields = ['id','city_code','city_name','abbreviation', 'state','state_name',  
                  'country_name', 'is_updated', 'created_at']
        read_only_fields = ['id', 'created_at', 'state_name', 'country_name']


class CityDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = City
        fields = '__all__'


class AreaListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list operations"""
    city_name = serializers.CharField(source="city.city_name", read_only=True)
    state_name = serializers.CharField(source="state.state_name", read_only=True)

    class Meta:
        model = Area
        fields = ['id','area_code','description', 'abbreviation', 'city', 'city_name', 'state','state_name','last_bill_ack_no',
                  'last_bill_ack_page_no','is_updated','created_at',
        ]
        read_only_fields = ['id', 'created_at', 'city_name', 'state_name', 'country_name']

class AreaDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for create/update operations"""

    class Meta:
        model = Area
        fields = '__all__'