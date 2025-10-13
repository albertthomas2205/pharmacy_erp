from django.db import models
from file_module.models import Designation
from city.models import City,State
from file_module.models import StoreCluster

# Create your models here.
class Employee(models.Model):
    employee_code = models.CharField(max_length=100, unique=True)
    employee_name = models.CharField(max_length=200)
    prefix_code = models.CharField(max_length=50, blank=True, null=True)
    designation = models.ForeignKey(Designation,on_delete=models.CASCADE,related_name='employees')
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='employees')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='employees')
    pincode = models.CharField(max_length=20, blank=True, null=True)
    phone_no = models.CharField(max_length=50, blank=True, null=True)
    cell_no = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    unique_identification_number = models.CharField(max_length=100, unique=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['employee_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['designation', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['employee_name']
        verbose_name = "Employee"
        verbose_name_plural = "Employees"

    def __str__(self):
        return f"{self.employee_code} → {self.employee_name}"
    

class SalesRep(models.Model):
    salesman_code = models.CharField(max_length=100, unique=True)
    salesman_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    password = models.CharField(max_length=128)  # store hashed password
    telephone = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="salesreps")
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="salesreps")

    billed_eligibility = models.BooleanField(default=False)
    billed_commission = models.DecimalField(max_digits=100, decimal_places=2, blank=True, null=True)

    store_cluster = models.ForeignKey(StoreCluster, on_delete=models.CASCADE, related_name="salesreps", blank=True, null=True)
    delivery_eligibility = models.BooleanField(default=False)

    mobile_number = models.CharField(max_length=50, blank=True, null=True)
    webaccess_password = models.CharField(max_length=128, blank=True, null=True)

    salesrep_type = models.CharField(max_length=100, blank=True, null=True)  
    allow_sms = models.BooleanField(default=False)

    enable_cash_pickup = models.BooleanField(default=False)
    cash_pickup_password = models.CharField(max_length=128, blank=True, null=True)

    aadhar_number = models.CharField(max_length=12, unique=True, blank=True, null=True) 
    alternate_code = models.CharField(max_length=100, blank=True, null=True)

    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["salesman_code"]),
            models.Index(fields=["-created_at"]),
            models.Index(fields=["city", "-created_at"]),
            models.Index(fields=["state", "-created_at"]),
            models.Index(fields=["store_cluster", "-created_at"]),
            models.Index(fields=["is_updated", "-created_at"]),
        ]
        ordering = ["salesman_name"]
        verbose_name = "Sales Representative"
        verbose_name_plural = "Sales Representatives"

    def __str__(self):
        return f"{self.salesman_code} → {self.salesman_name}"
    

class Doctor(models.Model):
    doctor_code = models.CharField(max_length=100, unique=True)
    doctor_name = models.CharField(max_length=200)
    caddress1 = models.TextField(blank=True, null=True)
    caddress2 = models.TextField(blank=True, null=True)
    caddress3 = models.TextField(blank=True, null=True)
    cpincode = models.CharField(max_length=20, blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="doctors")
    clandline_number = models.CharField(max_length=50, blank=True, null=True)
    cmobile_number = models.CharField(max_length=50, blank=True, null=True)
    license_no = models.CharField(max_length=100, unique=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["doctor_code"]),
            models.Index(fields=["-created_at"]),
            models.Index(fields=["city", "-created_at"]),
            models.Index(fields=["is_updated", "-created_at"]),
        ]
        ordering = ["doctor_name"]
        verbose_name = "Doctor"
        verbose_name_plural = "Doctors"

    def __str__(self):
        return f"{self.doctor_code} → {self.doctor_name}"


class ScheduleType(models.Model):
    schedule_code = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=300,null=True,blank=True)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=20, blank=True, null=True)  # could store hex code like #FF0000
    prescription_alert = models.BooleanField(default=False)

    patient_name = models.CharField(max_length=200)
    patient_address = models.TextField(blank=True, null=True)
    patient_mobile_number = models.CharField(max_length=50, blank=True, null=True)

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name="schedules")
    doctor_address = models.TextField(blank=True, null=True)  # optional override from Doctor
    doctor_mobile_number = models.CharField(max_length=50, blank=True, null=True)  # optional override

    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['schedule_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['doctor', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['description']
        verbose_name = "Schedule Type"
        verbose_name_plural = "Schedule Types"

    def __str__(self):
        return f"{self.schedule_code} → {self.description}"