from django.db import models

class Unit(models.Model):
    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=20, blank=True, null=True)
    order_level = models.IntegerField(default=0)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['order_level', 'code']
        verbose_name = "Unit"
        verbose_name_plural = "Units"

    def __str__(self):
        return f"{self.code} → {self.description}"

from django.db import models

class Tax(models.Model):
    TAX_MODE_CHOICES = [
        ('GST', 'GST'),
        ('VAT', 'VAT'),
        ('SERVICE', 'Service Tax'),
        # add more if needed
    ]

    tax_mode = models.CharField(max_length=50, choices=TAX_MODE_CHOICES)
    tax_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255)
    
    central_tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    local_tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    surcharge = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    tax_on_mrp = models.BooleanField(default=False)
    effective_tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    inactive = models.BooleanField(default=False)
    is_mrp_inclusive = models.BooleanField(default=False)
    commodity_code = models.CharField(max_length=50, blank=True, null=True)
    cess_tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    show_tax_value_at_display = models.BooleanField(default=False)

    applicable_for = models.CharField(max_length=100, blank=True, null=True)
    cess_based_on = models.CharField(max_length=100, blank=True, null=True)
    servtax_cess_based_on = models.CharField(max_length=100, blank=True, null=True)
    tax_computation = models.CharField(max_length=100, blank=True, null=True)

    service_tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    st_cess = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    st_educess = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    old_tax = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['tax_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Tax"
        verbose_name_plural = "Taxes"

    def __str__(self):
        return f"{self.tax_code} → {self.description}"

class SupplierCategory(models.Model):
    category_code = models.CharField(max_length=50, unique=True)
    category_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['category_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['category_name']
        verbose_name = "Supplier Category"
        verbose_name_plural = "Supplier Categories"

    def __str__(self):
        return f"{self.category_code} → {self.category_name}"
    
class SlabMaster(models.Model):
    SLAB_MODE_CHOICES = [
        ('FIXED', 'Fixed'),
        ('PERCENTAGE', 'Percentage'),
    ]

    slab_mode = models.CharField(max_length=50, choices=SLAB_MODE_CHOICES)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    rate_type = models.CharField(max_length=50)
    rate = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['slab_mode']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['slab_mode', 'quantity']
        verbose_name = "Slab Master"
        verbose_name_plural = "Slab Masters"

    def __str__(self):
        return f"{self.slab_mode} → {self.quantity} → {self.rate_type}"
    
class ProductGroup(models.Model):
    product_group_code = models.CharField(max_length=50, unique=True)
    product_group_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['product_group_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['product_group_name']
        verbose_name = "Product Group"
        verbose_name_plural = "Product Groups"

    def __str__(self):
        return f"{self.product_group_code} → {self.product_group_name}"
    
class Packing(models.Model):
    packing_code = models.CharField(max_length=50, unique=True)
    packing_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['packing_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['packing_name']
        verbose_name = "Packing"
        verbose_name_plural = "Packings"

    def __str__(self):
        return f"{self.packing_code} → {self.packing_name}"

class MasterReason(models.Model):
    reason_code = models.CharField(max_length=50, unique=True)
    reason_name = models.CharField(max_length=200)
    lock_batch = models.BooleanField(default=False)
    transaction_type = models.CharField(max_length=50)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['reason_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['reason_name']
        verbose_name = "Master Reason"
        verbose_name_plural = "Master Reasons"

    def __str__(self):
        return f"{self.reason_code} → {self.reason_name}"

class MarginMatrix(models.Model):
    MARK_MODE_CHOICES = [
        ('FIXED', 'Fixed'),
        ('PERCENTAGE', 'Percentage'),
    ]

    RATE_MODE_CHOICES = [
        ('MRP', 'MRP'),
        ('COST', 'Cost'),
    ]

    code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    from_margin = models.DecimalField(max_digits=10, decimal_places=2)
    to_margin = models.DecimalField(max_digits=10, decimal_places=2)
    mark_mode = models.CharField(max_length=50, choices=MARK_MODE_CHOICES)
    rate_mode = models.CharField(max_length=50, choices=RATE_MODE_CHOICES)
    matrix = models.CharField(max_length=100, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['code']
        verbose_name = "Margin Matrix"
        verbose_name_plural = "Margin Matrices"

    def __str__(self):
        return f"{self.code} → {self.description}"

class RackMaster(models.Model):
    rack_code = models.CharField(max_length=50, unique=True)
    rack_description = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['rack_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['rack_code']
        verbose_name = "Rack Master"
        verbose_name_plural = "Rack Masters"

    def __str__(self):
        return f"{self.rack_code} → {self.rack_description}"
    
class Location(models.Model):
    location_id = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    
    billing = models.BooleanField(default=False)
    inward_entry = models.BooleanField(default=False)
    issue = models.BooleanField(default=False)
    receipt = models.BooleanField(default=False)
    transfer_out = models.BooleanField(default=False)
    transfer_in = models.BooleanField(default=False)
    
    last_receipt_no = models.CharField(max_length=50, blank=True, null=True)
    inhouse_expiry = models.BooleanField(default=False)
    last_issue_no = models.CharField(max_length=50, blank=True, null=True)
    consider_least_uom = models.BooleanField(default=False)
    
    rate_type = models.CharField(max_length=50, blank=True, null=True)
    stock_adjustment = models.BooleanField(default=False)
    
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['location_id']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['location_id']
        verbose_name = "Location"
        verbose_name_plural = "Locations"

    def __str__(self):
        return f"{self.location_id} → {self.description}"

class IndentProductGroup(models.Model):
    indent_product_code = models.CharField(max_length=50, unique=True)
    indent_product_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['indent_product_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['indent_product_name']
        verbose_name = "Indent Product Group"
        verbose_name_plural = "Indent Product Groups"

    def __str__(self):
        return f"{self.indent_product_code} → {self.indent_product_name}"
    
class HSN(models.Model):
    code = models.CharField(max_length=50, unique=True)
    short_description = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['code']
        verbose_name = "HSN"
        verbose_name_plural = "HSNs"

    def __str__(self):
        return f"{self.code} → {self.short_description}"

class StoreCluster(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['name']
        verbose_name = "Store Cluster"
        verbose_name_plural = "Store Clusters"

    def __str__(self):
        return f"{self.code} → {self.name}"
    
class ExciseDuty(models.Model):
    excise_duty_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    abatement = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    applicable_for = models.CharField(max_length=100, blank=True, null=True)
    abatement_on = models.CharField(max_length=100, blank=True, null=True)
    cen_vat = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    edu_cess = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shedu_cess = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    remarks = models.TextField(blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['excise_duty_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['excise_duty_code']
        verbose_name = "Excise Duty"
        verbose_name_plural = "Excise Duties"

    def __str__(self):
        return f"{self.excise_duty_code} → {self.description}"

class Dosage(models.Model):
    dosage_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    dosage_details = models.TextField(blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['dosage_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['dosage_code']
        verbose_name = "Dosage"
        verbose_name_plural = "Dosages"

    def __str__(self):
        return f"{self.dosage_code} → {self.description}"

class Designation(models.Model):
    designation_code = models.CharField(max_length=50, unique=True)
    designation_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['designation_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['designation_name']
        verbose_name = "Designation"
        verbose_name_plural = "Designations"

    def __str__(self):
        return f"{self.designation_code} → {self.designation_name}"

class DeliverySlab(models.Model):
    delivery_slab_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    from_time = models.TimeField()
    to_time = models.TimeField()
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['delivery_slab_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['delivery_slab_code']
        verbose_name = "Delivery Slab"
        verbose_name_plural = "Delivery Slabs"

    def __str__(self):
        return f"{self.delivery_slab_code} → {self.description}"

class Currency(models.Model):
    currency_code = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    short_description = models.CharField(max_length=100, blank=True, null=True)
    exchange_rate = models.DecimalField(max_digits=12, decimal_places=4, default=1.0)
    currency_denomination = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['currency_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['currency_code']
        verbose_name = "Currency"
        verbose_name_plural = "Currencies"

    def __str__(self):
        return f"{self.currency_code} → {self.description}"

class Brand(models.Model):
    brand_code = models.CharField(max_length=50, unique=True)
    brand_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['brand_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['brand_name']
        verbose_name = "Brand"
        verbose_name_plural = "Brands"

    def __str__(self):
        return f"{self.brand_code} → {self.brand_name}"

class CreditDebitMaster(models.Model):
    credit_debit_id = models.CharField(max_length=50, unique=True)
    narration = models.CharField(max_length=200)
    mode = models.CharField(max_length=50)
    modifying_transaction = models.CharField(max_length=100, blank=True, null=True)
    charge_type = models.CharField(max_length=50, blank=True, null=True)
    charge_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    value_computation = models.CharField(max_length=50, blank=True, null=True)
    affect_item_cost = models.BooleanField(default=False)
    cost_calculation_on = models.CharField(max_length=50, blank=True, null=True)
    sac_code = models.CharField(max_length=50, blank=True, null=True)
    is_narration_compulsory = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['credit_debit_id']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['credit_debit_id']
        verbose_name = "Credit Debit Master"
        verbose_name_plural = "Credit Debit Masters"

    def __str__(self):
        return f"{self.credit_debit_id} → {self.narration}"

class CardType(models.Model):
    card_type = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200)
    service_charge_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    charge_modifiable = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['card_type']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['card_type']
        verbose_name = "Card Type"
        verbose_name_plural = "Card Types"

    def __str__(self):
        return f"{self.card_type} → {self.description}"

class Coupon(models.Model):
    coupon_type = models.CharField(max_length=50)
    coupon_description = models.CharField(max_length=200)
    other_charge_code = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['coupon_type']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['coupon_type']
        verbose_name = "Coupon"
        verbose_name_plural = "Coupons"

    def __str__(self):
        return f"{self.coupon_type} → {self.coupon_description}"

class DeliveryType(models.Model):
    delivery_code = models.CharField(max_length=50, unique=True)
    delivery_name = models.CharField(max_length=200)
    other_charges = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    charge_code = models.CharField(max_length=50, blank=True, null=True)
    settlement_type = models.CharField(max_length=50, blank=True, null=True)
    is_tracking_needed = models.BooleanField(default=False)
    enable_delivery_address = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['delivery_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['delivery_code']
        verbose_name = "Delivery Type"
        verbose_name_plural = "Delivery Types"

    def __str__(self):
        return f"{self.delivery_code} → {self.delivery_name}"

class OtherPaymentMode(models.Model):
    payment_mode_code = models.CharField(max_length=50, unique=True)
    payment_mode_name = models.CharField(max_length=200)
    alternate_code = models.CharField(max_length=50, blank=True, null=True)
    allowed_in_bill = models.BooleanField(default=False)
    allowed_in_payment = models.BooleanField(default=False)
    allowed_in_receipt = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['payment_mode_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['payment_mode_code']
        verbose_name = "Other Payment Mode"
        verbose_name_plural = "Other Payment Modes"

    def __str__(self):
        return f"{self.payment_mode_code} → {self.payment_mode_name}"

class Email(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    mail_id = models.EmailField(unique=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['mail_id']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['mail_id']
        verbose_name = "Email"
        verbose_name_plural = "Emails"

    def __str__(self):
        return f"{self.first_name} {self.last_name} → {self.mail_id}"

class Country(models.Model):
    country_code = models.CharField(max_length=10, unique=True)
    country_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=10, blank=True, null=True)
    is_gcc = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['country_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['country_name']
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return f"{self.country_code} → {self.country_name}"

class CustomerCategory(models.Model):
    category_code = models.CharField(max_length=50, unique=True)
    category_name = models.CharField(max_length=200)
    max_purchase_value_per_month = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    rate_category = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['category_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['category_code']
        verbose_name = "Customer Category"
        verbose_name_plural = "Customer Categories"

    def __str__(self):
        return f"{self.category_code} → {self.category_name}"