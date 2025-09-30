# admin.py
from django.contrib import admin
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


# Auto-register all models with default admin
models = [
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
]

for model in models:
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass
