from django.db import models

class Department(models.Model):
    category_code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    classification = models.CharField(max_length=100, blank=True, null=True)
    allow_billing = models.BooleanField(default=False)
    allow_stock_adj = models.BooleanField(default=False)
    series_name = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['category_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Department"
        verbose_name_plural = "Departments"

    def __str__(self):
        return f"{self.category_code} → {self.description}"

class Class(models.Model):
    sub_category_code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    category = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['sub_category_code']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
        ]
        ordering = ['-created_at']
        verbose_name = "Class"
        verbose_name_plural = "Classes"

    def __str__(self):
        return f"{self.sub_category_code} → {self.description}"
