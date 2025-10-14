from django.db import models

# Create your models here.

class Module(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['name']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return self.name
    
class SubModule(models.Model):
    CONTENT_TYPE_CHOICES = [
        ('FORM', 'Form'),
        ('FUNCTIONALITY', 'Functionality'),
        ('REPORT', 'Report'),
        ('DASHBOARD', 'Dashboard'),
    ]

    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='FORM')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='submodules')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # 🔹 Extra fields
    function_name = models.CharField(max_length=150, blank=True, null=True)
    create_url = models.CharField(max_length=255, blank=True, null=True)
    edit_url = models.CharField(max_length=255, blank=True, null=True)
    delete_url = models.CharField(max_length=255, blank=True, null=True)
    list_url = models.CharField(max_length=255, blank=True, null=True)
    detail_url = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['name']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.module.name} → {self.name}"


class Functionality(models.Model):
    submodule = models.ForeignKey('SubModule',on_delete=models.CASCADE, related_name='functionalities')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    function_name = models.CharField(max_length=150, blank=True, null=True)
    create_url = models.CharField(max_length=255, blank=True, null=True)
    edit_url = models.CharField(max_length=255, blank=True, null=True)
    delete_url = models.CharField(max_length=255, blank=True, null=True)
    list_url = models.CharField(max_length=255, blank=True, null=True)
    detail_url = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['name']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.submodule.module.name} → {self.submodule.name} → {self.name}"
    

class FunctionDefinition(models.Model):
    INPUT_TYPE_CHOICES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('email', 'Email'),
        ('password', 'Password'),
        ('date', 'Date'),
        ('datetime', 'DateTime'),
        ('time', 'Time'),
        ('textarea', 'Text Area'),
        ('select', 'Select Dropdown'),
        ('checkbox', 'Checkbox'),
        ('radio', 'Radio Button'),
        ('file', 'File Upload'),
        ('image', 'Image Upload'),
        ('url', 'URL'),
        ('tel', 'Telephone'),
        ('color', 'Color Picker'),
        ('range', 'Range Slider'),
        ('hidden', 'Hidden'),
    ]

    submodule = models.ForeignKey(
        "SubModule",
        on_delete=models.CASCADE,
        related_name="function_definitions"
    )
    label = models.CharField(max_length=150)  # Display label for the form field
    input_name = models.CharField(max_length=150)  # Input field name (like HTML "name")
    input_type = models.CharField(max_length=20, choices=INPUT_TYPE_CHOICES, default="text")
    is_required = models.BooleanField(default=False)
    placeholder = models.CharField(max_length=255, blank=True, null=True)
    options_api=models.CharField(max_length=500,null=True,blank=True)
    detail_api=models.CharField(max_length=500,null=True,blank=True)
    mapping=models.CharField(max_length=600,null=True,blank=True)
    values=models.CharField(max_length=500,null=True,blank=True)
    class Meta:
        indexes = [
            models.Index(fields=["submodule", "input_name"]),
        ]
        ordering = ["submodule", "id"]

    def __str__(self):
        return f"{self.submodule.name} → {self.label} ({self.input_type})"
    


class FunctionalityFunctionDefinition(models.Model):
    INPUT_TYPE_CHOICES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('email', 'Email'),
        ('password', 'Password'),
        ('date', 'Date'),
        ('datetime', 'DateTime'),
        ('time', 'Time'),
        ('textarea', 'Text Area'),
        ('select', 'Select Dropdown'),
        ('checkbox', 'Checkbox'),
        ('radio', 'Radio Button'),
        ('file', 'File Upload'),
        ('image', 'Image Upload'),
        ('url', 'URL'),
        ('tel', 'Telephone'),
        ('color', 'Color Picker'),
        ('range', 'Range Slider'),
        ('hidden', 'Hidden'),
    ]

    functionality = models.ForeignKey(
        "Functionality",
        on_delete=models.CASCADE,
        related_name="function_definitions"
    )
    label = models.CharField(max_length=150)  # Display label for the form field
    input_name = models.CharField(max_length=150)  # Input field name (like HTML "name")
    input_type = models.CharField(max_length=20, choices=INPUT_TYPE_CHOICES, default="text")
    is_required = models.BooleanField(default=False)
    placeholder = models.CharField(max_length=255, blank=True, null=True)
    options_api = models.CharField(max_length=500, null=True, blank=True)
    detail_api = models.CharField(max_length=500, null=True, blank=True)
    mapping = models.CharField(max_length=600, null=True, blank=True)
    values = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["functionality", "input_name"]),
        ]
        ordering = ["functionality", "id"]

    def __str__(self):
        return f"{self.functionality.submodule.name} → {self.functionality.name} → {self.label} ({self.input_type})"
