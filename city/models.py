from django.db import models
from file_module.models import Country

# Create your models here.
class State(models.Model):
    state_code = models.CharField(max_length=100, unique=True)
    state_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=100, blank=True, null=True)
    gst_code = models.CharField(max_length=100, blank=True, null=True)
    state_type = models.CharField(max_length=100, blank=True, null=True)  
    country = models.ForeignKey(Country,on_delete=models.CASCADE,related_name='states')
    is_updated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['state_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['country', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['state_name']
        verbose_name = "State"
        verbose_name_plural = "States"

    def __str__(self):
        return f"{self.state_code} → {self.state_name}"
    
class City(models.Model):
    city_code = models.CharField(max_length=100, unique=True)
    city_name = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=100, blank=True, null=True)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')
    is_updated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['city_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['city_name']
        verbose_name = "City"
        verbose_name_plural = "Cities"

    def __str__(self):
        return f"{self.city_code} → {self.city_name}"


class Area(models.Model):
    area_code = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=200)
    abbreviation = models.CharField(max_length=100, blank=True, null=True)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='areas')
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='areas')
    last_bill_ack_no = models.PositiveIntegerField(default=0)
    last_bill_ack_page_no = models.PositiveIntegerField(default=0)
    is_updated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['area_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['city', '-created_at']),
            models.Index(fields=['state', '-created_at']),
            models.Index(fields=['is_updated', '-created_at']),
        ]
        ordering = ['description']
        verbose_name = "Area"
        verbose_name_plural = "Areas"

    def __str__(self):
        return f"{self.area_code} → {self.description}"