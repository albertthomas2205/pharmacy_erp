from django.db import models
from employee.models import ScheduleType,SalesRep

class HSNCode(models.Model):
    hsn_code = models.CharField(max_length=10, unique=True)
    description = models.CharField(max_length=255, blank=True, null=True)

    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    cgst_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    sgst_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    igst_percentage = models.DecimalField(max_digits=5, decimal_places=2)

    is_tax_inclusive = models.BooleanField(default=False)

    # 👇 Instead of DrugSchedule
    schedule_type = models.ForeignKey(
        ScheduleType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hsn_codes"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['hsn_code']),
            models.Index(fields=['schedule_type']),
        ]
        ordering = ['hsn_code']

    def __str__(self):
        return f"{self.hsn_code}"
    
    
    

class Department(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class ProductGroup(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class HSNCode(models.Model):
    code = models.CharField(max_length=50)
    description = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.code


class Unit(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class TaxMaster(models.Model):
    tax_name = models.CharField(max_length=100)
    tax_percent = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.tax_name} - {self.tax_percent}%"


class ProductClass(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name




class Product(models.Model):
    # Basic Info
    code = models.CharField(max_length=50, blank=True, null=True)
    name = models.CharField(max_length=255)

    # Foreign Key Fields
    hsn_code = models.ForeignKey(HSNCode, on_delete=models.SET_NULL, null=True, blank=True)
    supplier = models.ForeignKey(SalesRep, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True)
    product_group = models.ForeignKey(ProductGroup, on_delete=models.SET_NULL, null=True, blank=True)
    unit_desc = models.ForeignKey(Unit, on_delete=models.SET_NULL, null=True, blank=True)
    class_name = models.ForeignKey(ProductClass, on_delete=models.SET_NULL, null=True, blank=True)

    schedule = models.ForeignKey(ScheduleType, on_delete=models.SET_NULL, null=True, blank=True, related_name="product_schedule")
    schedule_type = models.ForeignKey(ScheduleType, on_delete=models.SET_NULL, null=True, blank=True, related_name="schedule_type")

    # Tax
    tax = models.ForeignKey(TaxMaster, on_delete=models.SET_NULL, null=True, blank=True)
    is_tax_inclusive = models.BooleanField(default=False)

    # Other Details
    alt_code = models.CharField(max_length=50, blank=True, null=True)
    division = models.CharField(max_length=255, blank=True, null=True)
    packing = models.CharField(max_length=100, blank=True, null=True)

    # Stock & Unit
    sale_unit = models.CharField(max_length=255, blank=True, null=True)
    purchase_unit = models.CharField(max_length=255, blank=True, null=True)

    weight = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    volume = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    volume_by = models.CharField(max_length=255, blank=True, null=True)

    # Pricing
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    mrp = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    minimum_saleprice = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    item_cost = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    # Stock Levels
    total_stock = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    min_stk_level = models.IntegerField(blank=True, null=True)
    max_stk_level = models.IntegerField(blank=True, null=True)
    computed_min_stk = models.IntegerField(blank=True, null=True)
    computed_max_stk = models.IntegerField(blank=True, null=True)

    # Booleans
    ctrl_item = models.BooleanField(default=False)
    allow_fraction = models.BooleanField(default=False)
    offer = models.BooleanField(default=False)
    protected_item = models.BooleanField(default=False)
    rate_change_in_bill = models.BooleanField(default=False)
    cash_disc_not_eligible = models.BooleanField(default=False)
    allow_direct_purchase = models.BooleanField(default=False)
    batch_exp_compulsory = models.BooleanField(default=False)
    stk_not_maintained = models.BooleanField(default=False)
    price_change_option = models.BooleanField(default=False)
    allow_negative_margin = models.BooleanField(default=False)
    dont_check_cost_in_bill = models.BooleanField(default=False)
    dont_print_barcode = models.BooleanField(default=False)
    product_level_disc = models.BooleanField(default=False)
    rework_saleprice = models.BooleanField(default=False)
    multiple_input = models.BooleanField(default=False)
    allow_negative_stk = models.BooleanField(default=False)
    product_disc_compulsory = models.BooleanField(default=False)
    check_cost_in_return = models.BooleanField(default=False)
    is_top_product = models.BooleanField(default=False)
    allow_slab_billing = models.BooleanField(default=False)
    accept_remarks_bill = models.BooleanField(default=False)
    is_multi_batch = models.BooleanField(default=False)
    maintain_single_batch = models.BooleanField(default=False)
    is_mrp_product = models.BooleanField(default=False)
    web_status = models.BooleanField(default=False)
    compute_points_inbilling = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=False)
    is_gv_product = models.BooleanField(default=False)

    # Margins
    std_margin = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    default_disc = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    max_disc = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markup = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markdown = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markup_rate1 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markdown_rate1 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markup_rate2 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    markdown_rate2 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    retailer_margin = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    # Extra fields
    remarks = models.TextField(blank=True, null=True)
    product_strength = models.CharField(max_length=255, blank=True, null=True)
    expiry_allowed_month = models.IntegerField(blank=True, null=True)
    order_type = models.CharField(max_length=100, blank=True, null=True)
    batch_description = models.CharField(max_length=255, blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)
    product_remark = models.TextField(blank=True, null=True)
    order_unit = models.CharField(max_length=100, blank=True, null=True)

    # Web & Barcode
    web_name = models.CharField(max_length=255, blank=True, null=True)
    barcode_description = models.CharField(max_length=255, blank=True, null=True)
    barcode_type = models.CharField(max_length=255, blank=True, null=True)
    barcode_design = models.CharField(max_length=255, blank=True, null=True)

    # Misc fields
    lp_name = models.CharField(max_length=255, blank=True, null=True)
    lp_pack = models.CharField(max_length=100, blank=True, null=True)
    name_touch = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name
