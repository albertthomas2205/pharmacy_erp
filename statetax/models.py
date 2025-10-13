from django.db import models
from file_module.models import HSN
from city.models import State,City,Area
from company.models import Transport
from file_module.models import Currency,SupplierCategory,StoreCluster

class StateTaxCategoryForRate(models.Model):
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='tax_rates')
    hsn = models.ForeignKey(HSN, on_delete=models.CASCADE, related_name='tax_rates')
    from_range = models.DecimalField(max_digits=20, decimal_places=2)  
    to_range = models.DecimalField(max_digits=20, decimal_places=2)    
    gst = models.DecimalField(max_digits=20, decimal_places=2)       
    igst = models.DecimalField(max_digits=20, decimal_places=2)         
    created_by = models.CharField(max_length=150)                      
    created_date = models.DateTimeField(auto_now_add=True)
    modified_by = models.CharField(max_length=150, blank=True, null=True) 
    modified_date = models.DateTimeField(auto_now=True)
    is_updated = models.BooleanField(default=True)
    class Meta:
        indexes = [
            models.Index(fields=['state', 'hsn']),
            models.Index(fields=['-created_date']),
        ]
        verbose_name = "State Tax Category for Rate"
        verbose_name_plural = "State Tax Categories for Rate"
        ordering = ['state', 'hsn']

    def __str__(self):
        return f"{self.state.state_name} → {self.hsn.code} ({self.from_range}-{self.to_range})"
    

class Store(models.Model):
    store_code = models.CharField(max_length=100, unique=True)
    store_name = models.CharField(max_length=200)
    dealer_type = models.CharField(max_length=100, blank=True, null=True)
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="stores")
    pincode = models.CharField(max_length=20, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    fax = models.CharField(max_length=50, blank=True, null=True)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    dl_number = models.CharField(max_length=100, blank=True, null=True)
    cst_number = models.CharField(max_length=100, blank=True, null=True)
    tin_number = models.CharField(max_length=100, blank=True, null=True)
    is_warehouse = models.BooleanField(default=False)
    warehouse_code = models.CharField(max_length=100, blank=True, null=True)
    rate_category = models.CharField(max_length=100, blank=True, null=True)
    dshopaid_license_number = models.CharField(max_length=100, blank=True, null=True)
    rate_type = models.CharField(max_length=100, blank=True, null=True)
    transferout_export = models.CharField(max_length=100, blank=True, null=True)
    transport = models.ForeignKey(Transport, on_delete=models.SET_NULL, null=True, blank=True, related_name="stores")
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    store_cluster = models.ForeignKey(StoreCluster, on_delete=models.SET_NULL, null=True, blank=True, related_name="stores")
    currency = models.ForeignKey(Currency, on_delete=models.SET_NULL, null=True, blank=True, related_name="stores")
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="stores")
    alternate_store_code = models.CharField(max_length=100, blank=True, null=True)
    tan_number = models.CharField(max_length=100, blank=True, null=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["store_code"]),
            models.Index(fields=["-created_at"]),
            models.Index(fields=["city", "-created_at"]),
            models.Index(fields=["state", "-created_at"]),
            models.Index(fields=["is_updated", "-created_at"]),
        ]
        ordering = ["store_name"]
        verbose_name = "Store"
        verbose_name_plural = "Stores"

    def __str__(self):
        return f"{self.store_code} → {self.store_name}"
    

class Supplier(models.Model):
    supplier_code = models.CharField(max_length=100, unique=True)
    supplier_name = models.CharField(max_length=200)
    dealer_type = models.CharField(max_length=100, blank=True, null=True)
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    aadhar_number = models.CharField(max_length=50, blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='suppliers')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='suppliers')
    pincode = models.CharField(max_length=20, blank=True, null=True)
    telephone = models.CharField(max_length=50, blank=True, null=True)
    mobile_no = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    pan_number = models.CharField(max_length=50, blank=True, null=True)
    tan_number = models.CharField(max_length=50, blank=True, null=True)
    cst_number = models.CharField(max_length=50, blank=True, null=True)
    dl_number = models.CharField(max_length=50, blank=True, null=True)
    supplier_type = models.CharField(max_length=100, blank=True, null=True)
    tin = models.CharField(max_length=50, blank=True, null=True)
    vat_dealer_type = models.CharField(max_length=100, blank=True, null=True)
    payment_mode = models.CharField(max_length=100, blank=True, null=True)
    account_type = models.CharField(max_length=100, blank=True, null=True)
    product_type = models.CharField(max_length=100, blank=True, null=True)
    compute_product_disc = models.BooleanField(default=False)
    compute_overall_disc = models.BooleanField(default=False)
    calculate_tax_for_free = models.BooleanField(default=False)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='suppliers')
    return_mode = models.CharField(max_length=100, blank=True, null=True)
    less = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    return_adjustment = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    expiry_damage_less = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    contact_person1 = models.CharField(max_length=200, blank=True, null=True)
    supplier_category = models.ForeignKey(SupplierCategory, on_delete=models.CASCADE, related_name='suppliers', blank=True, null=True)
    contact_person2 = models.CharField(max_length=200, blank=True, null=True)
    contact_person1_phone = models.CharField(max_length=50, blank=True, null=True)
    contact_person2_phone = models.CharField(max_length=50, blank=True, null=True)
    item_cost_with_other_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    allow_sms = models.BooleanField(default=False)
    payment_at = models.CharField(max_length=100, blank=True, null=True)
    po_approval_required = models.BooleanField(default=False)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE, related_name='suppliers', blank=True, null=True)
    sales_rep_mobile_no = models.CharField(max_length=50, blank=True, null=True)
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    web_order_enabled = models.BooleanField(default=False)
    due_date_as_cheque_date = models.BooleanField(default=False)
    enable_for_tcs = models.BooleanField(default=False)
    enable_for_tds = models.BooleanField(default=False)
    inhouse_expiry_consider_free_as_salable = models.BooleanField(default=False)
    dl_number1 = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['supplier_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['area', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['supplier_name']
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"

    def __str__(self):
        return f"{self.supplier_code} → {self.supplier_name}"
