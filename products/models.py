from django.db import models
from employee.models import ScheduleType,SalesRep
from division.models import Division
from file_module.models import Unit,IndentProductGroup,ProductGroup,Brand,Tax,Packing,HSN,Dosage,MarginMatrix
from statetax.models import  Supplier
from category.models import Department,Class
from django.conf import settings
from datetime import datetime

# class Products(models.Model):
#     code = models.CharField(max_length=255, db_column="Code",unique=True)
#     name = models.CharField(max_length=255, db_column="Name")
#     hsn_code = models.ForeignKey(HSN,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     tax = models.ForeignKey(Tax,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     is_tax_inclusive = models.BooleanField(default=False, db_column="Is Tax Inclusive")
#     alt_code = models.CharField(max_length=255, null=True, blank=True, db_column="Alt Code")

#     division = models.ForeignKey(Division,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     packing = models.ForeignKey(Packing, on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     unit= models.ForeignKey(Unit,on_delete=models.CASCADE, null=True, blank=True,related_name='products')

#     department = models.ForeignKey(Department,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     product_group = models.ForeignKey(ProductGroup,on_delete=models.CASCADE, null=True, blank=True, related_name='products')
#     brand = models.ForeignKey(Brand,on_delete=models.CASCADE, null=True, blank=True,related_name='products')

#     barcode_description = models.CharField(max_length=255, null=True, blank=True, db_column="BarCodeDescription")
#     ctrl_or_dctrl_item = models.BooleanField(default=False,  null=True, blank=True, db_column="Ctrl or DCtrl Item")
    
#     supplier = models.ForeignKey(Supplier,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     treatment = models.CharField(max_length=255, null=True, blank=True, db_column="Treatment")
#     alt_supp = models.CharField(max_length=255, null=True, blank=True, db_column="Alt Supp")

#     sub_location = models.CharField(max_length=255, null=True, blank=True, db_column="Sub Location")
#     barcode_desc = models.CharField(max_length=255, null=True, blank=True, db_column="Barcode Desc")

#     product_type = models.CharField(max_length=255, null=True, blank=True, db_column="Product Type")
#     schedule = models.CharField(max_length=255, null=True, blank=True, db_column="Schedule")
#     schedule_type = models.ForeignKey(ScheduleType, on_delete=models.CASCADE,null=True,blank=True,related_name="products")

#     std_margin = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Std Margin")
#     margin_matrix = models.ForeignKey(MarginMatrix,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     rop_ratio = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="ROP Ratio")

#     order_unit = models.CharField(max_length=255, null=True, blank=True, db_column="Order Unit")
#     min_stk_level = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Min Stk Level")
#     max_stk_level = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Max Stk Level")

#     stk_type = models.CharField(max_length=255, null=True, blank=True, db_column="Stk Type")
#     weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Weight")

#     allow_fraction = models.BooleanField(default=False, db_column="Allow Fraction")
#     offer = models.BooleanField(default=False, db_column="Offer")
#     protected_item = models.BooleanField(default=False, db_column="Protected Item")
#     rate_change_in_bill = models.BooleanField(default=False, db_column="Rate change in Bill")
#     cash_disc_not_eligible = models.BooleanField(default=False, db_column="Cash disc not eligible")
#     allow_direct_purchase = models.BooleanField(default=False, db_column="Allow Direct Purchase")
#     batch_exp_compulsory = models.BooleanField(default=False, db_column="Batch & Exp Compulsory")
#     stk_not_maintained = models.BooleanField(default=False, db_column="Stk not maintained")

#     price_change_option = models.CharField(max_length=255, null=True, blank=True, db_column="Price change Option")
#     cst_other_tax = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Cst Other Tax")
#     conversion_case_lot = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="ConversionCase Lot")
#     conversion_unit_desc = models.CharField(max_length=255, null=True, blank=True, db_column="Convertion Unit Desc")

#     allow_negative_margin = models.BooleanField(default=False, db_column="Allow Negetive Margin")
#     max_disc = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Max Disc")
#     remarks = models.TextField(null=True, blank=True, db_column="Remarks")

#     dont_check_cost_in_bill = models.BooleanField(default=False, db_column="Don't Check Cost in Bill")
#     computed_min_stk = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Computed Min Stk")
#     computed_max_stk = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Computed Max Stk")

#     product_group = models.ForeignKey(ProductGroup,on_delete=models.CASCADE,  null=True, blank=True,related_name='products')
#     brand = models.ForeignKey(Brand,on_delete=models.CASCADE, null=True, blank=True,related_name='products')
#     product_strength = models.CharField(max_length=255, null=True, blank=True, db_column="ProductStrength")
#     pack_master = models.CharField(max_length=255, null=True, blank=True, db_column="PackMaster")

#     product_remark = models.TextField(null=True, blank=True, db_column="Product Remark")
#     default_disc = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Default Disc")
#     dont_print_barcode = models.BooleanField(default=False, db_column="Don't Print Barcode")

#     product_level_disc = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Product Level Disc")
#     markup = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Markup")
#     markdown = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MarkDown")
#     rework_saleprice = models.BooleanField(default=False, db_column="Rework SalePrice")
#     multiple_input = models.BooleanField(default=False, db_column="MultipleInput")

#     lp_name = models.CharField(max_length=255, null=True, blank=True, db_column="LP Name")
#     lp_pack = models.CharField(max_length=255, null=True, blank=True, db_column="Lp Pack")

#     allow_negative_stk = models.BooleanField(default=False, db_column="Allow Negative Stk")
#     expiry_allowed_month = models.IntegerField(null=True, blank=True, db_column="Expiry Allowed (Month)")

#     product_disc_compulsory = models.BooleanField(default=False, db_column="Product Disc Compulsory")
  
#     rate_group = models.CharField(max_length=255, null=True, blank=True, db_column="Rate Group")
#     check_cost_in_return = models.BooleanField(default=False, db_column="Check Cost in Return")
#     is_top_product = models.BooleanField(default=False, db_column="IsTop Product")
#     production_type = models.CharField(max_length=255, null=True, blank=True, db_column="Production Type")
#     allow_slab_billing = models.BooleanField(default=False, db_column="Allow Slab Billing")
#     barcode_design = models.CharField(max_length=255, null=True, blank=True, db_column="BarCodeDesign")
#     accept_remarks_bill = models.BooleanField(default=False, db_column="Accept Remarks (Bill)")
#     indent_product_group = models.ForeignKey(IndentProductGroup,on_delete=models.CASCADE, null=True, blank=True,related_name="products")

#     is_multi_batch = models.BooleanField(default=False, db_column="Is Multi Batch")
#     maintain_single_batch = models.BooleanField(default=False, db_column="Maintain Single Batch")

#     markup_rate1 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MarkUp Rate1")
#     markdown_rate1 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MarkDown Rate1")

#     retailer_margin = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Retailer Margin")

#     markup_rate2 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MarkUp Rate2")
#     markdown_rate2 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MarkDown Rate2")

#     order_type = models.CharField(max_length=255, null=True, blank=True, db_column="OrderType")
#     name_touch_screen = models.CharField(max_length=255, null=True, blank=True, db_column="Name(Touch Screen)")
#     is_gv_product = models.BooleanField(default=False, db_column="Is GV Product")

#     insurance_type = models.CharField(max_length=255, null=True, blank=True, db_column="Insurance Type")
#     ins_coverage_group = models.CharField(max_length=255, null=True, blank=True, db_column="Ins Coverage Group")

#     serial_number_range = models.CharField(max_length=255, null=True, blank=True, db_column="Serial Number (Range)")
#     gv_denomination = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="GV Denomination")

#     sale_price_computation = models.CharField(max_length=255, null=True, blank=True, db_column="SalePriceComputation")
#     sales_commission = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Sales Commission")

#     expiry_mfrdate_format = models.CharField(max_length=255, null=True, blank=True, db_column="Expiry MfrDate Format")
#     product_lifetime = models.IntegerField(null=True, blank=True, db_column="Product LifeTime")

#     dosage = models.ForeignKey(Dosage,models.CASCADE, null=True, blank=True,related_name='products')

#     is_mrp_product = models.BooleanField(default=False, db_column="Is MRP Product")
#     bulk_des = models.TextField(null=True, blank=True, db_column="Bulk Des")
#     minimum_sale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MinimumSalePrice")
#     splcess_amt = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="SplCESS Amt")

#     web_name = models.CharField(max_length=255, null=True, blank=True, db_column="Web Name")
#     web_status = models.CharField(max_length=255, null=True, blank=True, db_column="Web Status")

#     barcode_type = models.CharField(max_length=255, null=True, blank=True, db_column="BarcodeType")

#     compute_points_in_billing = models.BooleanField(default=False, db_column="Compute Points InBilling")

#     volume = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="Volume")
#     volume_by = models.CharField(max_length=255, null=True, blank=True, db_column="Volume By")

#     total_stock = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="TotalStock")
#     sale_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="SalePrice")
#     purchase_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="PurchasePrice")

#     mrp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="MRP")
#     item_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="ItemCost")

#     sale_unit = models.CharField(max_length=255, null=True, blank=True, db_column="SaleUnit")
#     purchase_unit = models.CharField(max_length=255, null=True, blank=True, db_column="Purchaseunit")

#     batch_description = models.CharField(max_length=255, null=True, blank=True, db_column="BatchDescription")
#     expiry_date = models.DateField(null=True, blank=True, db_column="ExpiryDate")

#     is_updated = models.BooleanField(default=False, db_column="IsUpdated")  
#     is_deleted = models.BooleanField(default=False)
#     def __str__(self):
#         return f"{self.name}"




class Products(models.Model):
    medicine_name = models.CharField(max_length=200, unique=True, db_index=True)
    composition = models.CharField(max_length=500, null=True, blank=True)
    hsn_code = models.CharField(max_length=20, null=True, blank=True)
    gst_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    # Audit fields
    is_deleted = models.BooleanField(default=False)
    inserted_at = models.DateTimeField(auto_now_add=True)
    # inserted_by = models.ForeignKey(
    #     settings.AUTH_USER_MODEL,
    #     on_delete=models.SET_NULL,
    #     null=True,
    #     blank=True,
    #     related_name="products_inserted"
    # )

    class Meta:
        indexes = [
            models.Index(fields=['medicine_name']),
        ]

    def __str__(self):
        return self.medicine_name
    

class ProductBatch(models.Model):
    product = models.ForeignKey(
        Products,
        on_delete=models.CASCADE,
        related_name="batches",
        db_index=True
    )
    batch_no = models.CharField(max_length=100, db_index=True)
    mfg_date = models.DateField(blank=True, null=True)
    expiry_date = models.DateField(blank=True, null=True)

    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    current_stock = models.IntegerField(default=0, null=True, blank=True)

    invoice_no = models.CharField(max_length=100, blank=True, null=True)
    supplier_name = models.CharField(max_length=255, blank=True, null=True)
    purchase_date = models.DateField(blank=True, null=True)

    # Audit fields
    is_deleted = models.BooleanField(default=False)
    inserted_at = models.DateTimeField(auto_now_add=True)
    # inserted_by = models.ForeignKey(
    #     settings.AUTH_USER_MODEL,
    #     on_delete=models.SET_NULL,
    #     null=True,
    #     blank=True,
    #     related_name="batches_inserted"
    # )

    class Meta:
        unique_together = ("product", "batch_no")
        indexes = [
            models.Index(fields=['product', 'batch_no']),
            models.Index(fields=['expiry_date']),
        ]

    def __str__(self):
        return f"{self.product.medicine_name} - Batch {self.batch_no}"
