from django.db import models

class Drug(models.Model):
    drug_code = models.CharField(max_length=50, unique=True)
    drug_name = models.CharField(max_length=200) 
    pregnancy = models.TextField(blank=True, null=True)
    lactation = models.TextField(blank=True, null=True)
    lab = models.TextField(blank=True, null=True)
    food = models.TextField(blank=True, null=True)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['drug_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Drug"
        verbose_name_plural = "Drugs"

    def __str__(self):
        return f"{self.drug_code} → {self.drug_name}"

from django.db import models

class DrugManufacturer(models.Model):
    drug_mfr_code = models.CharField(max_length=50, unique=True)
    drug_mfr_name = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['drug_mfr_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Drug Manufacturer"
        verbose_name_plural = "Drug Manufacturers"

    def __str__(self):
        return f"{self.drug_mfr_code} → {self.drug_mfr_name}"

class Strength(models.Model):
    strength_code = models.CharField(max_length=50, unique=True)
    strength = models.CharField(max_length=200)
    is_updated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['strength_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Strength"
        verbose_name_plural = "Strengths"

    def __str__(self):
        return f"{self.strength_code} → {self.strength}"