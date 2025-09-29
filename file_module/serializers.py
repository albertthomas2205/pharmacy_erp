from rest_framework import serializers
from .models import (
    Brand,
    CardType,
    Country,
    Coupon,
    CreditDebitMaster,
    Currency,
    DeliverySlab,
    DeliveryType,
    Dosage,
    Email,
    ExciseDuty,
    HSN,
    IndentProductGroup,
    Location,
    MasterReason,
    MarginMatrix,
    Packing,
    ProductGroup,
    RackMaster,
    SlabMaster,
    StoreCluster,
    SupplierCategory,
    Tax,
    Designation,
    OtherPaymentMode,
    Unit,
    CustomerCategory,
)

class UnitListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = [
            'id',
            'code',
            'description',
            'abbreviation',
            'order_level',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class UnitUpsertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = [
            'code',
            'description',
            'abbreviation',
            'order_level',
            'is_updated',
        ]

class TaxListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tax
        fields = [
            'id',
            'tax_mode',
            'tax_code',
            'description',
            'central_tax',
            'local_tax',
            'surcharge',
            'tax_on_mrp',
            'effective_tax_percentage',
            'inactive',
            'is_mrp_inclusive',
            'commodity_code',
            'cess_tax',
            'show_tax_value_at_display',
            'applicable_for',
            'cess_based_on',
            'servtax_cess_based_on',
            'tax_computation',
            'service_tax',
            'st_cess',
            'st_educess',
            'old_tax',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class TaxUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tax
        fields = [
            'tax_mode',
            'tax_code',
            'description',
            'central_tax',
            'local_tax',
            'surcharge',
            'tax_on_mrp',
            'effective_tax_percentage',
            'inactive',
            'is_mrp_inclusive',
            'commodity_code',
            'cess_tax',
            'show_tax_value_at_display',
            'applicable_for',
            'cess_based_on',
            'servtax_cess_based_on',
            'tax_computation',
            'service_tax',
            'st_cess',
            'st_educess',
            'old_tax',
            'is_updated',
        ]

class SupplierCategoryListSerializer(serializers.ModelSerializer):

    class Meta:
        model = SupplierCategory
        fields = [
            'id',
            'category_code',
            'category_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class SupplierCategoryUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = SupplierCategory
        fields = [
            'category_code',
            'category_name',
            'is_updated',
        ]

class SlabMasterListSerializer(serializers.ModelSerializer):

    class Meta:
        model = SlabMaster
        fields = [
            'id',
            'slab_mode',
            'quantity',
            'rate_type',
            'rate',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class SlabMasterUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = SlabMaster
        fields = [
            'slab_mode',
            'quantity',
            'rate_type',
            'rate',
        ]

class ProductGroupListSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductGroup
        fields = [
            'id',
            'product_group_code',
            'product_group_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class ProductGroupUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductGroup
        fields = [
            'product_group_code',
            'product_group_name',
            'is_updated',
        ]

class PackingListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Packing
        fields = [
            'id',
            'packing_code',
            'packing_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class PackingUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Packing
        fields = [
            'packing_code',
            'packing_name',
            'is_updated',
        ]

class MasterReasonListSerializer(serializers.ModelSerializer):

    class Meta:
        model = MasterReason
        fields = [
            'id',
            'reason_code',
            'reason_name',
            'lock_batch',
            'transaction_type',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class MasterReasonUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = MasterReason
        fields = [
            'reason_code',
            'reason_name',
            'lock_batch',
            'transaction_type',
            'is_updated',
        ]

class MarginMatrixListSerializer(serializers.ModelSerializer):

    class Meta:
        model = MarginMatrix
        fields = [
            'id',
            'code',
            'description',
            'from_margin',
            'to_margin',
            'mark_mode',
            'rate_mode',
            'matrix',
            'department',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class MarginMatrixUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = MarginMatrix
        fields = [
            'code',
            'description',
            'from_margin',
            'to_margin',
            'mark_mode',
            'rate_mode',
            'matrix',
            'department',
            'is_updated',
        ]

class RackMasterListSerializer(serializers.ModelSerializer):

    class Meta:
        model = RackMaster
        fields = [
            'id',
            'rack_code',
            'rack_description',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class RackMasterUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = RackMaster
        fields = [
            'rack_code',
            'rack_description',
            'is_updated',
        ]

class LocationListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Location
        fields = [
            'id',
            'location_id',
            'description',
            'abbreviation',
            'billing',
            'inward_entry',
            'issue',
            'receipt',
            'transfer_out',
            'transfer_in',
            'last_receipt_no',
            'inhouse_expiry',
            'last_issue_no',
            'consider_least_uom',
            'rate_type',
            'stock_adjustment',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class LocationUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Location
        fields = [
            'location_id',
            'description',
            'abbreviation',
            'billing',
            'inward_entry',
            'issue',
            'receipt',
            'transfer_out',
            'transfer_in',
            'last_receipt_no',
            'inhouse_expiry',
            'last_issue_no',
            'consider_least_uom',
            'rate_type',
            'stock_adjustment',
            'is_updated',
        ]

class IndentProductGroupListSerializer(serializers.ModelSerializer):

    class Meta:
        model = IndentProductGroup
        fields = [
            'id',
            'indent_product_code',
            'indent_product_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class IndentProductGroupUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = IndentProductGroup
        fields = [
            'indent_product_code',
            'indent_product_name',
            'is_updated',
        ]

class HSNListSerializer(serializers.ModelSerializer):

    class Meta:
        model = HSN
        fields = [
            'id',
            'code',
            'short_description',
            'description',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class HSNUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = HSN
        fields = [
            'code',
            'short_description',
            'description',
            'is_updated',
        ]

class StoreClusterListSerializer(serializers.ModelSerializer):

    class Meta:
        model = StoreCluster
        fields = [
            'id',
            'code',
            'name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class StoreClusterUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = StoreCluster
        fields = [
            'code',
            'name',
            'is_updated',
        ]

class ExciseDutyListSerializer(serializers.ModelSerializer):

    class Meta:
        model = ExciseDuty
        fields = [
            'id',
            'excise_duty_code',
            'description',
            'abbreviation',
            'abatement',
            'applicable_for',
            'abatement_on',
            'cen_vat',
            'edu_cess',
            'shedu_cess',
            'remarks',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class ExciseDutyUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = ExciseDuty
        fields = [
            'excise_duty_code',
            'description',
            'abbreviation',
            'abatement',
            'applicable_for',
            'abatement_on',
            'cen_vat',
            'edu_cess',
            'shedu_cess',
            'remarks',
            'is_updated',
        ]

class DosageListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Dosage
        fields = [
            'id',
            'dosage_code',
            'description',
            'abbreviation',
            'color',
            'dosage_details',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DosageUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Dosage
        fields = [
            'dosage_code',
            'description',
            'abbreviation',
            'color',
            'dosage_details',
            'is_updated',
        ]

class DesignationListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Designation
        fields = [
            'id',
            'designation_code',
            'designation_name',
            'abbreviation',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DesignationUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Designation
        fields = [
            'designation_code',
            'designation_name',
            'abbreviation',
            'is_updated',
        ]

class DeliverySlabListSerializer(serializers.ModelSerializer):

    class Meta:
        model = DeliverySlab
        fields = [
            'id',
            'delivery_slab_code',
            'description',
            'from_time',
            'to_time',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DeliverySlabUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = DeliverySlab
        fields = [
            'delivery_slab_code',
            'description',
            'from_time',
            'to_time',
            'is_updated',
        ]

class CurrencyListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Currency
        fields = [
            'id',
            'currency_code',
            'description',
            'short_description',
            'exchange_rate',
            'currency_denomination',
            'color',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CurrencyUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Currency
        fields = [
            'currency_code',
            'description',
            'short_description',
            'exchange_rate',
            'currency_denomination',
            'color',
            'is_updated',
        ]

class BrandListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand
        fields = [
            'id',
            'brand_code',
            'brand_name',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class BrandUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand
        fields = [
            'brand_code',
            'brand_name',
            'is_updated',
        ]

class CreditDebitMasterListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CreditDebitMaster
        fields = [
            'id',
            'credit_debit_id',
            'narration',
            'mode',
            'modifying_transaction',
            'charge_type',
            'charge_value',
            'value_computation',
            'affect_item_cost',
            'cost_calculation_on',
            'sac_code',
            'is_narration_compulsory',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CreditDebitMasterUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = CreditDebitMaster
        fields = [
            'credit_debit_id',
            'narration',
            'mode',
            'modifying_transaction',
            'charge_type',
            'charge_value',
            'value_computation',
            'affect_item_cost',
            'cost_calculation_on',
            'sac_code',
            'is_narration_compulsory',
            'is_updated',
        ]

class CardTypeListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CardType
        fields = [
            'id',
            'card_type',
            'description',
            'service_charge_percentage',
            'charge_modifiable',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CardTypeUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = CardType
        fields = [
            'card_type',
            'description',
            'service_charge_percentage',
            'charge_modifiable',
            'is_updated',
        ]

class CouponListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Coupon
        fields = [
            'id',
            'coupon_type',
            'coupon_description',
            'other_charge_code',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CouponUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Coupon
        fields = [
            'coupon_type',
            'coupon_description',
            'other_charge_code',
            'is_updated',
        ]

class DeliveryTypeListSerializer(serializers.ModelSerializer):

    class Meta:
        model = DeliveryType
        fields = [
            'id',
            'delivery_code',
            'delivery_name',
            'other_charges',
            'charge_code',
            'settlement_type',
            'is_tracking_needed',
            'enable_delivery_address',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class DeliveryTypeUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = DeliveryType
        fields = [
            'delivery_code',
            'delivery_name',
            'other_charges',
            'charge_code',
            'settlement_type',
            'is_tracking_needed',
            'enable_delivery_address',
            'is_updated',
        ]

class OtherPaymentModeListSerializer(serializers.ModelSerializer):

    class Meta:
        model = OtherPaymentMode
        fields = [
            'id',
            'payment_mode_code',
            'payment_mode_name',
            'alternate_code',
            'allowed_in_bill',
            'allowed_in_payment',
            'allowed_in_receipt',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class OtherPaymentModeUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = OtherPaymentMode
        fields = [
            'payment_mode_code',
            'payment_mode_name',
            'alternate_code',
            'allowed_in_bill',
            'allowed_in_payment',
            'allowed_in_receipt',
            'is_updated',
        ]

class EmailListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Email
        fields = [
            'id',
            'first_name',
            'last_name',
            'mail_id',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class EmailUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Email
        fields = [
            'first_name',
            'last_name',
            'mail_id',
            'is_updated',
        ]

class CountryListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = [
            'id',
            'country_code',
            'country_name',
            'abbreviation',
            'is_gcc',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CountryUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = Country
        fields = [
            'country_code',
            'country_name',
            'abbreviation',
            'is_gcc',
            'is_updated',
        ]

class CustomerCategoryListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CustomerCategory
        fields = [
            'id',
            'category_code',
            'category_name',
            'max_purchase_value_per_month',
            'rate_category',
            'is_updated',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'is_active', 'created_at']

class CustomerCategoryUpsertSerializer(serializers.ModelSerializer):

    class Meta:
        model = CustomerCategory
        fields = [
            'category_code',
            'category_name',
            'max_purchase_value_per_month',
            'rate_category',
            'is_updated',
        ]