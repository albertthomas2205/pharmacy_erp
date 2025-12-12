from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.cache import cache
from .models import Products,ProductBatch
from .serializers import ProductSerializer,ProductBatchSerializer,GetProductSerializer

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

# from decimal import Decimal

import asyncio
# from django.core.cache import cache
# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from channels.layers import get_channel_layer
# from .models import Products
# from .serializers import ProductSerializer


# # ------------------------------------------------------------
# # 🔥 CACHE INVALIDATION
# # ------------------------------------------------------------

# def _invalidate_product_cache():
#     cache.delete('products_metadata')
#     cache.delete_pattern('products_list_*')

#     current_version = cache.get('products_cache_version', 1)
#     cache.set('products_cache_version', current_version + 1, timeout=None)


# # ------------------------------------------------------------
# # 🔥 WEBSOCKET NOTIFICATION SYSTEM (100% FIXED)
# # ------------------------------------------------------------

# async function that sends WS notification
async def send_ws_notification(data: dict):
    channel_layer = get_channel_layer()
    await channel_layer.group_send(
        "products_group",
        {
            "type": "product_notification",
            "message": data
        }
    )

# sync wrapper for DRF (safe – no async loop conflict)
def send_notification(data: dict):
    asyncio.run(send_ws_notification(data))


# # ------------------------------------------------------------
# # 🔥 CREATE / RESTORE PRODUCT
# # ------------------------------------------------------------
# from decimal import Decimal

# @api_view(['POST'])
# def create_product(request):
#     code = request.data.get("code")
#     name = request.data.get("name")
#     req_stock = request.data.get("total_stock", 0)

#     if not code:
#         return Response({
#             "status": "error",
#             "status_code": 400,
#             "message": "Product code is required"
#         }, status=400)

#     # Convert req_stock -> Decimal (IMPORTANT FIX)
#     try:
#         req_stock = Decimal(str(req_stock))
#     except:
#         req_stock = Decimal("0")

#     try:
#         # Product already exists
#         product = Products.objects.get(code=code)

#         # ----------------------------------------------------
#         # CASE 1: Restore soft deleted product
#         # ----------------------------------------------------
#         if product.is_deleted:
#             serializer = ProductSerializer(product, data=request.data, partial=True)

#             if serializer.is_valid():
#                 serializer.save(is_deleted=False)
#                 _invalidate_product_cache()

#                 send_notification({
#                     "event": "product_restored",
#                     "message": f"Product '{code}' restored successfully",
#                     "data": serializer.data
#                 })

#                 return Response({
#                     "status": "ok",
#                     "status_code": 200,
#                     "message": "Product restored successfully",
#                     "data": serializer.data
#                 }, status=200)

#             return Response({
#                 "status": "error",
#                 "status_code": 400,
#                 "message": "Failed to restore product",
#                 "errors": serializer.errors
#             }, status=400)

#         # ----------------------------------------------------
#         # CASE 2: Product exists → update stock
#         # ----------------------------------------------------
#         old_stock = product.total_stock or Decimal("0")
#         new_stock = old_stock + req_stock  # ✔ WORKS NOW (Decimal + Decimal)

#         product.total_stock = new_stock
#         product.save()

#         _invalidate_product_cache()

#         send_notification({
#             "event": "stock_updated",
#             "message": f"Stock updated for '{code}'",
#             "data": {
#                 "code": code,
#                 "total_stock": str(new_stock)
#             }
#         })

#         return Response({
#             "status": "ok",
#             "status_code": 200,
#             "message": "Stock updated successfully",
#             "data": {
#                 "code": code,
#                 "total_stock": str(new_stock)
#             }
#         }, status=200)

#     except Products.DoesNotExist:
#         # ----------------------------------------------------
#         # CASE 3: Create new product
#         # ----------------------------------------------------
#         serializer = ProductSerializer(data=request.data)

#         if serializer.is_valid():
#             serializer.save()
#             _invalidate_product_cache()

#             send_notification({
#                 "event": "product_created",
#                 "message": f"Product '{code}' created successfully",
#                 "data": serializer.data
#             })

#             return Response({
#                 "status": "ok",
#                 "status_code": 201,
#                 "message": "Product created successfully",
#                 "data": serializer.data
#             }, status=201)

#         return Response({
#             "status": "error",
#             "status_code": 400,
#             "message": "Product creation failed",
#             "errors": serializer.errors
#         }, status=400)



# # -------------------- LIST --------------------
# @api_view(['GET'])
# def list_products(request):
#     products = Products.objects.filter(is_deleted=False)
#     serializer = ProductSerializer(products, many=True)
#     return Response({
#         "status": "ok",
#         "status_code": 200,
#         "data": serializer.data
#     }, status=200)


# # -------------------- RETRIEVE --------------------
# @api_view(['GET'])
# def get_product(request, pk):
#     try:
#         product = Products.objects.get(pk=pk, is_deleted=False)
#     except Products.DoesNotExist:
#         return Response({
#             "status": "error",
#             "status_code": 404,
#             "message": "Product not found"
#         }, status=404)

#     serializer = ProductSerializer(product)
#     return Response({
#         "status": "ok",
#         "status_code": 200,
#         "data": serializer.data
#     }, status=200)


# # -------------------- UPDATE --------------------
# @api_view(['PUT', 'PATCH'])
# def update_product(request, pk):
#     try:
#         product = Products.objects.get(pk=pk, is_deleted=False)
#     except Products.DoesNotExist:
#         return Response({
#             "status": "error",
#             "status_code": 404,
#             "message": "Product not found"
#         }, status=404)

#     serializer = ProductSerializer(product, data=request.data, partial=True)
#     if serializer.is_valid():
#         serializer.save()

#         # Cache invalidation
#         cache.delete('products_metadata')
#         cache.delete_pattern('products_list_*')
#         current_version = cache.get('products_cache_version', 1)
#         cache.set('products_cache_version', current_version + 1, timeout=None)

#         return Response({
#             "status": "ok",
#             "status_code": 200,
#             "message": "Product updated successfully",
#             "data": serializer.data
#         }, status=200)

#     return Response({
#         "status": "error",
#         "status_code": 400,
#         "message": "Update failed",
#         "errors": serializer.errors
#     }, status=400)


# # -------------------- DELETE (SOFT DELETE) --------------------
# @api_view(['DELETE'])
# def delete_product(request, pk):
#     try:
#         product = Products.objects.get(pk=pk, is_deleted=False)
#         product.is_deleted = True
#         product.save()

#         # Cache invalidation
#         cache.delete('products_metadata')
#         cache.delete_pattern('products_list_*')
#         current_version = cache.get('products_cache_version', 1)
#         cache.set('products_cache_version', current_version + 1, timeout=None)

#         return Response({
#             "status": "ok",
#             "status_code": 200,
#             "message": "Product soft-deleted successfully"
#         }, status=200)

#     except Products.DoesNotExist:
#         return Response({
#             "status": "error",
#             "status_code": 404,
#             "message": "Product not found or already deleted"
#         }, status=404)



@api_view(["POST"])
def create_product_with_batch(request):

    medicine_name = request.data.get("medicine_name")
    composition = request.data.get("composition")
    batch_no = request.data.get("batch_no")

    if not medicine_name or not composition or not batch_no:
        return Response({"error": "medicine_name, composition, batch_no required"}, status=400)

    # -------------------------------------
    # ❗1. CHECK IF ANOTHER PRODUCT ALREADY USES SAME BATCH
    # -------------------------------------
    batch_conflict = ProductBatch.objects.filter(
        batch_no__iexact=batch_no
    ).exclude(
        product__medicine_name__iexact=medicine_name,
        product__composition__iexact=composition
    ).first()

    if batch_conflict:
        return Response({
            "status": "error",
            "message": "This batch number is already used for a DIFFERENT product."
        }, status=400)

    # -----------------------------------------
    # 2. CHECK IF PRODUCT EXISTS
    # -----------------------------------------
    existing_product = Products.objects.filter(
        medicine_name__iexact=medicine_name,
        composition__iexact=composition
    ).first()

    # =======================================================
    # CASE A → PRODUCT EXISTS
    # =======================================================
    if existing_product:

        product_reactivated = False

        # Reactivate if soft-deleted
        if existing_product.is_deleted:
            existing_product.is_deleted = False
            existing_product.save()
            product_reactivated = True

        # -----------------------------------------
        # 3. CHECK IF BATCH EXISTS FOR THIS PRODUCT
        # -----------------------------------------
        existing_batch = ProductBatch.objects.filter(
            product=existing_product,
            batch_no__iexact=batch_no
        ).first()

        # ===============================================================
        # CASE A1 → BATCH EXISTS → UPDATE STOCK
        # ===============================================================
        if existing_batch:

            batch_reactivated = False

            if existing_batch.is_deleted:
                existing_batch.is_deleted = False
                batch_reactivated = True

            added_stock = int(request.data.get("current_stock", 0))
            existing_batch.current_stock = (existing_batch.current_stock or 0) + added_stock

            # Update optional fields
            for field in [
                "mfg_date", "expiry_date", "selling_price",
                "purchase_price", "invoice_no", "supplier_name",
                "purchase_date"
            ]:
                value = request.data.get(field)
                if value:
                    setattr(existing_batch, field, value)

            existing_batch.save()

            # 🔔 WebSocket Notification
            if product_reactivated:
                send_notification({
                    "type": "product_reactivated",
                    "product_id": existing_product.id,
                })
            elif batch_reactivated:
                send_notification({
                    "type": "batch_reactivated",
                    "product_id": existing_product.id,
                    "batch_no": existing_batch.batch_no
                })
            else:
                send_notification({
                    "type": "batch_stock_updated",
                    "product_id": existing_product.id,
                    "batch_no": existing_batch.batch_no,
                    "updated_stock": existing_batch.current_stock
                })

            return Response({
                "status": "success",
                "message": "Existing batch stock updated",
                "product": ProductSerializer(existing_product).data,
                "batch": ProductBatchSerializer(existing_batch).data
            })

        # ===============================================================
        # CASE A2 → PRODUCT EXISTS → BATCH DOES NOT EXIST → CREATE NEW
        # ===============================================================
        batch_serializer = ProductBatchSerializer(data=request.data)

        if batch_serializer.is_valid():
            new_batch = batch_serializer.save(
                product=existing_product,
                # inserted_by=request.user
            )

            send_notification({
                "type": "batch_added",
                "product_id": existing_product.id,
                "batch_no": new_batch.batch_no
            })

            return Response({
                "status": "success",
                "message": "New batch added to existing product",
                "product": ProductSerializer(existing_product).data,
                "batch": batch_serializer.data
            }, status=201)

        return Response(batch_serializer.errors, status=400)

    # ===============================================================
    # CASE B → PRODUCT DOES NOT EXIST → CREATE PRODUCT + BATCH
    # ===============================================================
    product_serializer = ProductSerializer(data=request.data)

    if product_serializer.is_valid():
        product = product_serializer.save()

        batch_serializer = ProductBatchSerializer(data=request.data)

        if batch_serializer.is_valid():
            new_batch = batch_serializer.save(
                product=product,
              
            )

            send_notification({
                "type": "new_product",
                "product_id": product.id,
                "batch_no": new_batch.batch_no,
            })

            return Response({
                "status": "success",
                "message": "New product and batch created",
                "product": product_serializer.data,
                "batch": batch_serializer.data
            }, status=201)

        return Response(batch_serializer.errors, status=400)

    return Response(product_serializer.errors, status=400)




# ------------------------
# List all products (exclude soft-deleted)
# ------------------------
@api_view(['GET'])
def list_products(request):
    products = Products.objects.filter(is_deleted=False)
    serializer = GetProductSerializer(products, many=True)
    return Response(serializer.data)

# ------------------------
# Soft delete a product
# ------------------------
@api_view(['DELETE'])
def soft_delete_product(request, product_id):
    try:
        product = Products.objects.get(id=product_id)
    except Products.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)

    if product.is_deleted:
        return Response({"status": "info", "message": "Product is already soft deleted."})

    product.is_deleted = True
    product.save()
    return Response({"status": "success", "message": f"Product '{product.medicine_name}' soft deleted."})



# ------------------------
# Reactivate a soft-deleted product (optional)
# ------------------------
@api_view(['POST'])
def reactivate_product(request, product_id):
    try:
        product = Products.objects.get(id=product_id)
    except Products.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)

    if not product.is_deleted:
        return Response({"status": "info", "message": "Product is already active."})

    product.is_deleted = False
    product.save()
    return Response({"status": "success", "message": f"Product '{product.medicine_name}' reactivated."})