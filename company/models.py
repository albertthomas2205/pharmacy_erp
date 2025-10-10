from django.db import models
from city.models import City,State

class Company(models.Model):
    company_code = models.CharField(max_length=200, unique=True)
    company_name = models.CharField(max_length=300)
    abbreviation = models.CharField(max_length=300, blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='companies')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='companies')
    pincode = models.CharField(max_length=20, blank=True, null=True)
    contact_person = models.CharField(max_length=200, blank=True, null=True)
    telephone = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    company_url = models.URLField(blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['company_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['company_name']
        verbose_name = "Company"
        verbose_name_plural = "Companies"

    def __str__(self):
        return f"{self.company_code} → {self.company_name}"

class Transport(models.Model):
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='transports')
    pincode = models.CharField(max_length=20, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    mobile = models.CharField(max_length=50, blank=True, null=True)
    contact_person = models.CharField(max_length=200, blank=True, null=True)
    transport_type = models.CharField(max_length=100)  # e.g., "Truck", "Van", "Courier"
    transporter_id = models.CharField(max_length=100, unique=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['transporter_id']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['transporter_id']
        verbose_name = "Transport"
        verbose_name_plural = "Transports"

    def __str__(self):
        return f"{self.transporter_id} → {self.contact_person or 'Unknown'}"
    


class Manufacturer(models.Model):
    mfr_code = models.CharField(max_length=200, unique=True)
    mfr_name = models.CharField(max_length=300)
    abbreviation = models.CharField(max_length=300, blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='manufacturers')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='manufacturers')
    pincode = models.CharField(max_length=20, blank=True, null=True)
    contact_person = models.CharField(max_length=200, blank=True, null=True)
    contact_person1 = models.CharField(max_length=200, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    fax = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    cst_no = models.CharField(max_length=100, blank=True, null=True)
    tin_no = models.CharField(max_length=100, blank=True, null=True)
    print_format = models.CharField(max_length=200, blank=True, null=True)
    st = models.CharField(max_length=100, blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['mfr_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['mfr_name']
        verbose_name = "Manufacturer"
        verbose_name_plural = "Manufacturers"

    def __str__(self):
        return f"{self.mfr_code} → {self.mfr_name}"