from django.db import models
from city.models import City,State,Area
from file_module.models import Designation
from employee.models import SalesRep
from file_module.models import Country,DeliveryType,CustomerCategory
from company.models import Company,Transport
from employee.models import Doctor

class Division(models.Model):
    division_code = models.CharField(max_length=100, unique=True)
    division_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    
    mfr_code = models.CharField(max_length=100, blank=True, null=True)
    telephone = models.CharField(max_length=50, blank=True, null=True)
    fax = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    password = models.CharField(max_length=128, blank=True, null=True)

    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='divisions')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='divisions')
    pincode = models.CharField(max_length=20, blank=True, null=True)

    contact_person = models.CharField(max_length=200, blank=True, null=True)
    cp_designation = models.ForeignKey(Designation, on_delete=models.SET_NULL, related_name='divisions', blank=True, null=True)
    cp_telephone = models.CharField(max_length=50, blank=True, null=True)
    cp_mobile_no = models.CharField(max_length=50, blank=True, null=True)
    cp_fax = models.CharField(max_length=50, blank=True, null=True)
    cp_email = models.EmailField(blank=True, null=True)
    cp_address1 = models.TextField(blank=True, null=True)
    cp_address2 = models.TextField(blank=True, null=True)
    cp_address3 = models.TextField(blank=True, null=True)
    cp_city = models.ForeignKey(City, on_delete=models.SET_NULL, related_name='cp_divisions', blank=True, null=True)
    cp_state = models.ForeignKey(State, on_delete=models.SET_NULL, related_name='cp_divisions', blank=True, null=True)

    stock_to_sale_ratio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    direct_stockist = models.BooleanField(default=False)
    before_exp_in_days_exd = models.IntegerField(blank=True, null=True)
    after_exp_in_days_exd = models.IntegerField(blank=True, null=True)
    print_format = models.CharField(max_length=100, blank=True, null=True)
    non_moving_days1 = models.IntegerField(blank=True, null=True)
    non_moving_days2 = models.IntegerField(blank=True, null=True)
    rop_ratio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    expiry_days_of_stock_sale = models.IntegerField(blank=True, null=True)
    printer_name = models.CharField(max_length=200, blank=True, null=True)
    print_option = models.CharField(max_length=100, blank=True, null=True)
    division_type = models.CharField(max_length=100, blank=True, null=True)

    division_sales_rep = models.ForeignKey(
        SalesRep,
        on_delete=models.SET_NULL,
        related_name='divisions',
        blank=True,
        null=True
    )
    sales_rep_contact_no = models.CharField(max_length=50, blank=True, null=True)

    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['division_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['division_sales_rep', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['division_name']
        verbose_name = "Division"
        verbose_name_plural = "Divisions"

    def __str__(self):
        return f"{self.division_code} → {self.division_name}"
    

class Customer(models.Model):
    # Basic details
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=300)
    dealer_type = models.CharField(max_length=100, blank=True, null=True)
    customer_type = models.CharField(max_length=100, blank=True, null=True)
    sex = models.CharField(max_length=10, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    anniversary_date = models.DateField(blank=True, null=True)
    age = models.PositiveIntegerField(blank=True, null=True)

    # Contact and address
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='customers')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='customers')
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='customers', blank=True, null=True)
    pincode = models.CharField(max_length=20, blank=True, null=True)
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='customers', blank=True, null=True)

    # Contact information
    telephone_res = models.CharField(max_length=50, blank=True, null=True)
    telephone_off = models.CharField(max_length=50, blank=True, null=True)
    mobile_number = models.CharField(max_length=50, blank=True, null=True)
    fax = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    whatsapp_number = models.CharField(max_length=50, blank=True, null=True)

    # Identification
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    unique_identification_number = models.CharField(max_length=100, blank=True, null=True)
    pan_number = models.CharField(max_length=20, blank=True, null=True)
    tan_number = models.CharField(max_length=20, blank=True, null=True)
    vat_dealer_type = models.CharField(max_length=50, blank=True, null=True)

    # Company and related foreign keys
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='customers')
    transport = models.ForeignKey(Transport, on_delete=models.SET_NULL, related_name='customers', blank=True, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, related_name='customers', blank=True, null=True)
    delivery_type = models.ForeignKey(DeliveryType, on_delete=models.SET_NULL, related_name='customers', blank=True, null=True)
    customer_category = models.ForeignKey(CustomerCategory, on_delete=models.SET_NULL, related_name='customers', blank=True, null=True)

    # Billing and financials
    allow_credit = models.BooleanField(default=False)
    credit_limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_mode = models.CharField(max_length=100, blank=True, null=True)
    rate_category = models.CharField(max_length=50, blank=True, null=True)
    rate_type = models.CharField(max_length=50, blank=True, null=True)
    max_no_of_bill_allowed = models.PositiveIntegerField(default=0)
    max_purchase_per_month = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    sales_return_discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    reverse_overdue_bill_discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    cheque_postdate_limit = models.PositiveIntegerField(default=0)

    # Loyalty and miscellaneous
    is_quotation_available = models.BooleanField(default=False)
    customer_loyalty_account_type = models.CharField(max_length=50, blank=True, null=True)
    loyalty_id = models.CharField(max_length=100, blank=True, null=True)
    allow_for_billing = models.BooleanField(default=True)
    print_outstanding_in_bill = models.BooleanField(default=False)
    reminder_required = models.BooleanField(default=False)
    disc_allow_sms = models.BooleanField(default=False)
    bill_delivery_mode = models.CharField(max_length=50, blank=True, null=True)
    enable_for_tcs = models.BooleanField(default=False)
    enable_for_tds = models.BooleanField(default=False)
    compute_points_in_billing = models.BooleanField(default=False)
    is_updated = models.BooleanField(default=True)

    # Additional information
    contact_person = models.CharField(max_length=200, blank=True, null=True)
    contact_person2 = models.CharField(max_length=200, blank=True, null=True)
    dis = models.CharField(max_length=100, blank=True, null=True)
    last_admission_number = models.CharField(max_length=100, blank=True, null=True)
    last_discharge_datetime = models.DateTimeField(blank=True, null=True)
    alt_code123 = models.CharField(max_length=100, blank=True, null=True)
    default_product = models.CharField(max_length=200, blank=True, null=True)
    patient_name = models.CharField(max_length=200, blank=True, null=True)
    maximum_line_in_single_bill = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['company', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['name']
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return f"{self.code} → {self.name}"
