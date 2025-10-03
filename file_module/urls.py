from django.urls import path
from .views import (
    create_unit, list_units, update_unit, unit_detail, deactivate_unit,
    create_tax, list_taxes, update_tax, tax_detail, deactivate_tax,
    create_supplier_category, list_supplier_categories, update_supplier_category, supplier_category_detail, deactivate_supplier_category,
    create_slab_master, list_slab_masters, update_slab_master, slab_master_detail, deactivate_slab_master,
    create_product_group, list_product_groups, update_product_group, product_group_detail, deactivate_product_group,
    create_packing, list_packings, update_packing, packing_detail, deactivate_packing,
    create_master_reason, list_master_reasons, update_master_reason, master_reason_detail, deactivate_master_reason,
    create_margin_matrix, list_margin_matrices, update_margin_matrix, margin_matrix_detail, deactivate_margin_matrix,
    create_rack_master, list_rack_masters, update_rack_master, rack_master_detail, deactivate_rack_master,
    create_location, list_locations, update_location, location_detail, deactivate_location,
    create_indent_product_group, list_indent_product_groups, update_indent_product_group, indent_product_group_detail, deactivate_indent_product_group,
    create_hsn, list_hsns, update_hsn, hsn_detail, deactivate_hsn,
    create_store_cluster, list_store_clusters, update_store_cluster, store_cluster_detail, deactivate_store_cluster,
    create_excise_duty, list_excise_duties, update_excise_duty, excise_duty_detail, deactivate_excise_duty,
    create_dosage, list_dosages, update_dosage, dosage_detail, deactivate_dosage,
    create_designation, list_designations, update_designation, designation_detail, deactivate_designation,
    create_delivery_slab, list_delivery_slabs, update_delivery_slab, delivery_slab_detail, deactivate_delivery_slab,
    create_currency, list_currencies, update_currency, currency_detail, deactivate_currency,
    create_brand, list_brands, update_brand, brand_detail, deactivate_brand,
    create_credit_debit, list_credit_debits, update_credit_debit, credit_debit_detail, deactivate_credit_debit,
    create_card_type, list_card_types, update_card_type, card_type_detail, deactivate_card_type,
    create_coupon, list_coupons, update_coupon, coupon_detail, deactivate_coupon,
    create_delivery_type, list_delivery_types, update_delivery_type, delivery_type_detail, deactivate_delivery_type,
    create_other_payment_mode, list_other_payment_modes, update_other_payment_mode, other_payment_mode_detail, deactivate_other_payment_mode,
    create_email, list_emails, update_email, email_detail, deactivate_email,
    create_country, list_countries, update_country, country_detail, deactivate_country,
    create_customer_category, list_customer_categories, update_customer_category, customer_category_detail, deactivate_customer_category
)

urlpatterns = [
    # =========================
    # UNIT URLS
    # =========================
    path('units/create/', create_unit, name='create_unit'),
    path('units/list/', list_units, name='list_units'),
    path('units/update/<int:pk>/', update_unit, name='update_unit'),
    path('units/detail/<int:pk>/', unit_detail, name='unit_detail'),
    path('units/deactivate/<int:pk>/', deactivate_unit, name='deactivate_unit'),

    # =========================
    # TAX URLS
    # =========================
    path('taxes/create/', create_tax, name='create_tax'),
    path('taxes/list/', list_taxes, name='list_taxes'),
    path('taxes/update/<int:pk>/', update_tax, name='update_tax'),
    path('taxes/detail/<int:pk>/', tax_detail, name='tax_detail'),
    path('taxes/deactivate/<int:pk>/', deactivate_tax, name='deactivate_tax'),

    # =========================
    # SUPPLIER CATEGORY URLS
    # =========================
    path('supplier-categories/create/', create_supplier_category, name='create_supplier_category'),
    path('supplier-categories/list/', list_supplier_categories, name='list_supplier_categories'),
    path('supplier-categories/update/<int:pk>/', update_supplier_category, name='update_supplier_category'),
    path('supplier-categories/detail/<int:pk>/', supplier_category_detail, name='supplier_category_detail'),
    path('supplier-categories/deactivate/<int:pk>/', deactivate_supplier_category, name='deactivate_supplier_category'),

    # =========================
    # SLAB MASTER URLS
    # =========================
    path('slabs/create/', create_slab_master, name='create_slab_master'),
    path('slabs/list/', list_slab_masters, name='list_slab_masters'),
    path('slabs/update/<int:pk>/', update_slab_master, name='update_slab_master'),
    path('slabs/detail/<int:pk>/', slab_master_detail, name='slab_master_detail'),
    path('slabs/deactivate/<int:pk>/', deactivate_slab_master, name='deactivate_slab_master'),

    # =========================
    # PRODUCT GROUP URLS
    # =========================
    path('product-groups/create/', create_product_group, name='create_product_group'),
    path('product-groups/list/', list_product_groups, name='list_product_groups'),
    path('product-groups/update/<int:pk>/', update_product_group, name='update_product_group'),
    path('product-groups/detail/<int:pk>/', product_group_detail, name='product_group_detail'),
    path('product-groups/deactivate/<int:pk>/', deactivate_product_group, name='deactivate_product_group'),

    # =========================
    # PACKING URLS
    # =========================
    path('packings/create/', create_packing, name='create_packing'),
    path('packings/list/', list_packings, name='list_packings'),
    path('packings/update/<int:pk>/', update_packing, name='update_packing'),
    path('packings/detail/<int:pk>/', packing_detail, name='packing_detail'),
    path('packings/deactivate/<int:pk>/', deactivate_packing, name='deactivate_packing'),

    # =========================
    # MASTER REASON URLS
    # =========================
    path('master-reasons/create/', create_master_reason, name='create_master_reason'),
    path('master-reasons/list/', list_master_reasons, name='list_master_reasons'),
    path('master-reasons/update/<int:pk>/', update_master_reason, name='update_master_reason'),
    path('master-reasons/detail/<int:pk>/', master_reason_detail, name='master_reason_detail'),
    path('master-reasons/deactivate/<int:pk>/', deactivate_master_reason, name='deactivate_master_reason'),

    # =========================
    # MARGIN MATRIX URLS
    # =========================
    path('margin-matrices/create/', create_margin_matrix, name='create_margin_matrix'),
    path('margin-matrices/list/', list_margin_matrices, name='list_margin_matrices'),
    path('margin-matrices/update/<int:pk>/', update_margin_matrix, name='update_margin_matrix'),
    path('margin-matrices/detail/<int:pk>/', margin_matrix_detail, name='margin_matrix_detail'),
    path('margin-matrices/deactivate/<int:pk>/', deactivate_margin_matrix, name='deactivate_margin_matrix'),

    # =========================
    # RACK MASTER URLS
    # =========================
    path('rack-masters/create/', create_rack_master, name='create_rack_master'),
    path('rack-masters/list/', list_rack_masters, name='list_rack_masters'),
    path('rack-masters/update/<int:pk>/', update_rack_master, name='update_rack_master'),
    path('rack-masters/detail/<int:pk>/', rack_master_detail, name='rack_master_detail'),
    path('rack-masters/deactivate/<int:pk>/', deactivate_rack_master, name='deactivate_rack_master'),

    # =========================
    # LOCATION URLS
    # =========================
    path('locations/create/', create_location, name='create_location'),
    path('locations/list/', list_locations, name='list_locations'),
    path('locations/update/<int:pk>/', update_location, name='update_location'),
    path('locations/detail/<int:pk>/', location_detail, name='location_detail'),
    path('locations/deactivate/<int:pk>/', deactivate_location, name='deactivate_location'),

    # =========================
    # INDENT PRODUCT GROUP URLS
    # =========================
    path('indent-product-groups/create/', create_indent_product_group, name='create_indent_product_group'),
    path('indent-product-groups/list/', list_indent_product_groups, name='list_indent_product_groups'),
    path('indent-product-groups/update/<int:pk>/', update_indent_product_group, name='update_indent_product_group'),
    path('indent-product-groups/detail/<int:pk>/', indent_product_group_detail, name='indent_product_group_detail'),
    path('indent-product-groups/deactivate/<int:pk>/', deactivate_indent_product_group, name='deactivate_indent_product_group'),

    # =========================
    # HSN URLS
    # =========================
    path('hsns/create/', create_hsn, name='create_hsn'),
    path('hsns/list/', list_hsns, name='list_hsns'),
    path('hsns/update/<int:pk>/', update_hsn, name='update_hsn'),
    path('hsns/detail/<int:pk>/', hsn_detail, name='hsn_detail'),
    path('hsns/deactivate/<int:pk>/', deactivate_hsn, name='deactivate_hsn'),

    # =========================
    # STORE CLUSTER URLS
    # =========================
    path('store-clusters/create/', create_store_cluster, name='create_store_cluster'),
    path('store-clusters/list/', list_store_clusters, name='list_store_clusters'),
    path('store-clusters/update/<int:pk>/', update_store_cluster, name='update_store_cluster'),
    path('store-clusters/detail/<int:pk>/', store_cluster_detail, name='store_cluster_detail'),
    path('store-clusters/deactivate/<int:pk>/', deactivate_store_cluster, name='deactivate_store_cluster'),

    # =========================
    # EXCISE DUTY URLS
    # =========================
    path('excise-duties/create/', create_excise_duty, name='create_excise_duty'),
    path('excise-duties/list/', list_excise_duties, name='list_excise_duties'),
    path('excise-duties/update/<int:pk>/', update_excise_duty, name='update_excise_duty'),
    path('excise-duties/detail/<int:pk>/', excise_duty_detail, name='excise_duty_detail'),
    path('excise-duties/deactivate/<int:pk>/', deactivate_excise_duty, name='deactivate_excise_duty'),

    # =========================
    # DOSAGE URLS
    # =========================
    path('dosages/create/', create_dosage, name='create_dosage'),
    path('dosages/list/', list_dosages, name='list_dosages'),
    path('dosages/update/<int:pk>/', update_dosage, name='update_dosage'),
    path('dosages/detail/<int:pk>/', dosage_detail, name='dosage_detail'),
    path('dosages/deactivate/<int:pk>/', deactivate_dosage, name='deactivate_dosage'),

    # =========================
    # DESIGNATION URLS
    # =========================
    path('designations/create/', create_designation, name='create_designation'),
    path('designations/list/', list_designations, name='list_designations'),
    path('designations/update/<int:pk>/', update_designation, name='update_designation'),
    path('designations/detail/<int:pk>/', designation_detail, name='designation_detail'),
    path('designations/deactivate/<int:pk>/', deactivate_designation, name='deactivate_designation'),

    # =========================
    # DELIVERY SLAB URLS
    # =========================
    path('delivery-slabs/create/', create_delivery_slab, name='create_delivery_slab'),
    path('delivery-slabs/list/', list_delivery_slabs, name='list_delivery_slabs'),
    path('delivery-slabs/update/<int:pk>/', update_delivery_slab, name='update_delivery_slab'),
    path('delivery-slabs/detail/<int:pk>/', delivery_slab_detail, name='delivery_slab_detail'),
    path('delivery-slabs/deactivate/<int:pk>/', deactivate_delivery_slab, name='deactivate_delivery_slab'),

    # =========================
    # CURRENCY URLS
    # =========================
    path('currencies/create/', create_currency, name='create_currency'),
    path('currencies/list/', list_currencies, name='list_currencies'),
    path('currencies/update/<int:pk>/', update_currency, name='update_currency'),
    path('currencies/detail/<int:pk>/', currency_detail, name='currency_detail'),
    path('currencies/deactivate/<int:pk>/', deactivate_currency, name='deactivate_currency'),

    # =========================
    # BRAND URLS
    # =========================
    path('brands/create/', create_brand, name='create_brand'),
    path('brands/list/', list_brands, name='list_brands'),
    path('brands/update/<int:pk>/', update_brand, name='update_brand'),
    path('brands/detail/<int:pk>/', brand_detail, name='brand_detail'),
    path('brands/deactivate/<int:pk>/', deactivate_brand, name='deactivate_brand'),

    # =========================
    # CREDIT DEBIT MASTER URLS
    # =========================
    path('credit-debit-masters/create/', create_credit_debit, name='create_credit_debit_master'),
    path('credit-debit-masters/list/', list_credit_debits, name='list_credit_debit_masters'),
    path('credit-debit-masters/update/<int:pk>/', update_credit_debit, name='update_credit_debit_master'),
    path('credit-debit-masters/detail/<int:pk>/', credit_debit_detail, name='credit_debit_master_detail'),
    path('credit-debit-masters/deactivate/<int:pk>/', deactivate_credit_debit, name='deactivate_credit_debit_master'),

    # =========================
    # CARD TYPE URLS
    # =========================
    path('card-types/create/', create_card_type, name='create_card_type'),
    path('card-types/list/', list_card_types, name='list_card_types'),
    path('card-types/update/<int:pk>/', update_card_type, name='update_card_type'),
    path('card-types/detail/<int:pk>/', card_type_detail, name='card_type_detail'),
    path('card-types/deactivate/<int:pk>/', deactivate_card_type, name='deactivate_card_type'),

    # =========================
    # COUPON URLS
    # =========================
    path('coupons/create/', create_coupon, name='create_coupon'),
    path('coupons/list/', list_coupons, name='list_coupons'),
    path('coupons/update/<int:pk>/', update_coupon, name='update_coupon'),
    path('coupons/detail/<int:pk>/', coupon_detail, name='coupon_detail'),
    path('coupons/deactivate/<int:pk>/', deactivate_coupon, name='deactivate_coupon'),

    # =========================
    # DELIVERY TYPE URLS
    # =========================
    path('delivery-types/create/', create_delivery_type, name='create_delivery_type'),
    path('delivery-types/list/', list_delivery_types, name='list_delivery_types'),
    path('delivery-types/update/<int:pk>/', update_delivery_type, name='update_delivery_type'),
    path('delivery-types/detail/<int:pk>/', delivery_type_detail, name='delivery_type_detail'),
    path('delivery-types/deactivate/<int:pk>/', deactivate_delivery_type, name='deactivate_delivery_type'),

    # =========================
    # OTHER PAYMENT MODE URLS
    # =========================
    path('other-payment-modes/create/', create_other_payment_mode, name='create_other_payment_mode'),
    path('other-payment-modes/list/', list_other_payment_modes, name='list_other_payment_modes'),
    path('other-payment-modes/update/<int:pk>/', update_other_payment_mode, name='update_other_payment_mode'),
    path('other-payment-modes/detail/<int:pk>/', other_payment_mode_detail, name='other_payment_mode_detail'),
    path('other-payment-modes/deactivate/<int:pk>/', deactivate_other_payment_mode, name='deactivate_other_payment_mode'),

    # =========================
    # EMAIL URLS
    # =========================
    path('emails/create/', create_email, name='create_email'),
    path('emails/list/', list_emails, name='list_emails'),
    path('emails/update/<int:pk>/', update_email, name='update_email'),
    path('emails/detail/<int:pk>/', email_detail, name='email_detail'),
    path('emails/deactivate/<int:pk>/', deactivate_email, name='deactivate_email'),

    # =========================
    # COUNTRY URLS
    # =========================
    path('countries/create/', create_country, name='create_country'),
    path('countries/list/', list_countries, name='list_countries'),
    path('countries/update/<int:pk>/', update_country, name='update_country'),
    path('countries/detail/<int:pk>/', country_detail, name='country_detail'),
    path('countries/deactivate/<int:pk>/', deactivate_country, name='deactivate_country'),

    # =========================
    # CUSTOMER CATEGORY URLS
    # =========================
    path('customer-categories/create/', create_customer_category, name='create_customer_category'),
    path('customer-categories/list/', list_customer_categories, name='list_customer_categories'),
    path('customer-categories/update/<int:pk>/', update_customer_category, name='update_customer_category'),
    path('customer-categories/detail/<int:pk>/', customer_category_detail, name='customer_category_detail'),
    path('customer-categories/deactivate/<int:pk>/', deactivate_customer_category, name='deactivate_customer_category'),
]
