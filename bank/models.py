from django.db import models
from statetax.models import Supplier
from city.models import City,State
from django.conf import settings

class CustomerBank(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='customer_banks')
    bank_code = models.CharField(max_length=100, unique=True)
    bank_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    telephone = models.IntegerField(null=True,blank=True)
    email = models.EmailField(blank=True, null=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='customer_banks')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='customer_banks')
    pincode = models.IntegerField(null=True,blank=True)
    ifsc_code = models.CharField(max_length=50, blank=True, null=True)
    account_no = models.IntegerField(null=True,blank=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['bank_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['supplier', '-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['bank_name']
        verbose_name = "Customer Bank"
        verbose_name_plural = "Customer Banks"

    def __str__(self):
        return f"{self.bank_code} → {self.bank_name}"

class UserBank(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='banks')
    bank_code = models.CharField(max_length=50)
    bank_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=50, blank=True, null=True)
    telephone = models.IntegerField(null=True,blank=True)
    email = models.EmailField(blank=True, null=True)
    account_no = models.IntegerField(null=True,blank=True)
    address1 = models.TextField(blank=True, null=True)
    address2 = models.TextField(blank=True, null=True)
    address3 = models.TextField(blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='user_banks')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='user_banks')
    pincode = models.IntegerField(null=True,blank=True)
    old_code = models.CharField(max_length=100, blank=True, null=True)
    cheque_template = models.CharField(max_length=200, blank=True, null=True)
    eligible_for_cash_pickup = models.BooleanField(default=False)
    ifsc_code = models.CharField(max_length=50, blank=True, null=True)
    is_updated = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['bank_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['bank_name']
        verbose_name = "User Bank"
        verbose_name_plural = "User Banks"

    def __str__(self):
        return f"{self.bank_code} → {self.bank_name}"