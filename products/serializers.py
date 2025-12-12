from rest_framework import serializers
from .models import Products,ProductBatch
from django.db import models

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Products
        fields = [ 'medicine_name','composition']

class ProductBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductBatch
        exclude = ['product']
        
        
        
class GetProductSerializer(serializers.ModelSerializer):
    total_stock = serializers.SerializerMethodField()

    class Meta:
        model = Products
        fields = ['id', 'medicine_name', 'composition', 'hsn_code', 'gst_percent', 'is_deleted', 'inserted_at', 'total_stock']

    def get_total_stock(self, obj):
        # Sum current_stock of all non-deleted batches
        return obj.batches.filter(is_deleted=False).aggregate(total=models.Sum('current_stock'))['total'] or 0