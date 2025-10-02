from django.db.models import Q
from django.core.cache import cache
import hashlib

from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status

from .models import *
from .serializers import *
from accounts.pagination import OptimizedLoopingAdPagination
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class BurstRateThrottle(UserRateThrottle):
    scope = 'burst'

class SustainedRateThrottle(UserRateThrottle):
    scope = 'sustained'

# Reuse your throttles
class UpdateRateThrottle(UserRateThrottle):
    scope = 'update'

class DeleteRateThrottle(UserRateThrottle):
    scope = 'delete'

# =========================
# UNIT VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_unit(request):
    serializer = UnitUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("units_*")
        version = cache.get("units_cache_version", 1)
        cache.set("units_cache_version", version + 1)

        return Response({
            "status": "ok",
            "message": "Unit created successfully",
            "data": UnitListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": "Unit creation failed", "data": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_units(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"units_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('units_cache_version', 1)
    versioned_key = f"units_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Units fetched successfully (cached)", "data": cached})

    queryset = Unit.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(code__icontains=search_query) | Q(description__icontains=search_query) | Q(abbreviation__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = UnitListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Units fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_unit(request, pk):
    try:
        obj = Unit.objects.get(pk=pk)
    except Unit.DoesNotExist:
        return Response({"status": "error", "message": "Unit not found", "data": None}, status=404)

    serializer = UnitUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("units_*")
        version = cache.get("units_cache_version", 1)
        cache.set("units_cache_version", version + 1)

        return Response({"status": "ok", "message": "Unit updated successfully", "data": UnitListSerializer(obj).data})
    return Response({"status": "error", "message": "Unit update failed", "data": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def unit_detail(request, pk):
    try:
        obj = Unit.objects.get(pk=pk)
    except Unit.DoesNotExist:
        return Response({"status": "error", "message": "Unit not found", "data": None}, status=404)
    return Response({"status": "ok", "message": "Unit fetched successfully", "data": UnitListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_unit(request, pk):
    try:
        obj = Unit.objects.get(pk=pk)
    except Unit.DoesNotExist:
        return Response({"status": "error", "message": "Unit not found", "data": None}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("units_*")
    version = cache.get("units_cache_version", 1)
    cache.set("units_cache_version", version + 1)

    message = "Unit activated successfully" if obj.is_active else "Unit deactivated successfully"
    return Response({"status": "ok", "message": message, "data": None})

# =========================
# TAX VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_tax(request):
    serializer = TaxUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("taxes_*")
        version = cache.get("taxes_cache_version", 1)
        cache.set("taxes_cache_version", version + 1)
        return Response({"status": "ok", "message": "Tax created successfully", "data": TaxListSerializer(obj).data}, status=201)
    return Response({"status": "error", "message": "Tax creation failed", "data": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_taxes(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"taxes_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('taxes_cache_version', 1)
    versioned_key = f"taxes_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Taxes fetched successfully (cached)", "data": cached})

    queryset = Tax.objects.all()
    if search_query:
        queryset = queryset.filter(Q(tax_code__icontains=search_query) | Q(description__icontains=search_query))
    if char_filter:
        queryset = queryset.filter(tax_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = TaxListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Taxes fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_tax(request, pk):
    try:
        obj = Tax.objects.get(pk=pk)
    except Tax.DoesNotExist:
        return Response({"status": "error", "message": "Tax not found", "data": None}, status=404)

    serializer = TaxUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("taxes_*")
        version = cache.get("taxes_cache_version", 1)
        cache.set("taxes_cache_version", version + 1)
        return Response({"status": "ok", "message": "Tax updated successfully", "data": TaxListSerializer(obj).data})
    return Response({"status": "error", "message": "Tax update failed", "data": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def tax_detail(request, pk):
    try:
        obj = Tax.objects.get(pk=pk)
    except Tax.DoesNotExist:
        return Response({"status": "error", "message": "Tax not found", "data": None}, status=404)
    return Response({"status": "ok", "message": "Tax fetched successfully", "data": TaxListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_tax(request, pk):
    try:
        obj = Tax.objects.get(pk=pk)
    except Tax.DoesNotExist:
        return Response({"status": "error", "message": "Tax not found", "data": None}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("taxes_*")
    version = cache.get("taxes_cache_version", 1)
    cache.set("taxes_cache_version", version + 1)

    message = "Tax activated successfully" if obj.is_active else "Tax deactivated successfully"
    return Response({"status": "ok", "message": message, "data": None})

# =========================
# SUPPLIER CATEGORY VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_supplier_category(request):
    serializer = SupplierCategoryUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        # Clear cache for supplier categories
        cache.delete_pattern("supplier_categories_*")
        version = cache.get("supplier_categories_cache_version", 1)
        cache.set("supplier_categories_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Supplier category created successfully",
            "data": SupplierCategoryListSerializer(obj).data
        }, status=201)
    return Response({
        "status": "error",
        "message": "Supplier category creation failed",
        "data": serializer.errors
    }, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_supplier_categories(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"supplier_categories_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('supplier_categories_cache_version', 1)
    versioned_key = f"supplier_categories_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Supplier categories fetched successfully (cached)",
            "data": cached
        })

    queryset = SupplierCategory.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(category_code__icontains=search_query) |
            Q(category_name__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(category_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = SupplierCategoryListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Supplier categories fetched successfully",
        "data": response_data
    })

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_supplier_category(request, pk):
    try:
        obj = SupplierCategory.objects.get(pk=pk)
    except SupplierCategory.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier category not found",
            "data": None
        }, status=404)

    serializer = SupplierCategoryUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        # Clear cache for supplier categories
        cache.delete_pattern("supplier_categories_*")
        version = cache.get("supplier_categories_cache_version", 1)
        cache.set("supplier_categories_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Supplier category updated successfully",
            "data": SupplierCategoryListSerializer(obj).data
        })
    return Response({
        "status": "error",
        "message": "Supplier category update failed",
        "data": serializer.errors
    }, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def supplier_category_detail(request, pk):
    try:
        obj = SupplierCategory.objects.get(pk=pk)
    except SupplierCategory.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier category not found",
            "data": None
        }, status=404)
    return Response({
        "status": "ok",
        "message": "Supplier category fetched successfully",
        "data": SupplierCategoryListSerializer(obj).data
    })

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_supplier_category(request, pk):
    try:
        obj = SupplierCategory.objects.get(pk=pk)
    except SupplierCategory.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier category not found",
            "data": None
        }, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    # Clear cache for supplier categories
    cache.delete_pattern("supplier_categories_*")
    version = cache.get("supplier_categories_cache_version", 1)
    cache.set("supplier_categories_cache_version", version + 1)

    message = "Supplier category activated successfully" if obj.is_active else "Supplier category deactivated successfully"
    return Response({
        "status": "ok",
        "message": message,
        "data": None
    })

# =========================
# SLAB MASTER VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_slab_master(request):
    serializer = SlabMasterUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        # Clear cache for slab masters
        cache.delete_pattern("slab_masters_*")
        version = cache.get("slab_masters_cache_version", 1)
        cache.set("slab_masters_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Slab master created successfully",
            "data": SlabMasterListSerializer(obj).data
        }, status=201)
    return Response({
        "status": "error",
        "message": "Slab master creation failed",
        "data": serializer.errors
    }, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_slab_masters(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"slab_masters_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('slab_masters_cache_version', 1)
    versioned_key = f"slab_masters_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Slab masters fetched successfully (cached)",
            "data": cached
        })

    queryset = SlabMaster.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(rate_type__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(rate_type__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = SlabMasterListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Slab masters fetched successfully",
        "data": response_data
    })

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_slab_master(request, pk):
    try:
        obj = SlabMaster.objects.get(pk=pk)
    except SlabMaster.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Slab master not found",
            "data": None
        }, status=404)

    serializer = SlabMasterUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        # Clear cache for slab masters
        cache.delete_pattern("slab_masters_*")
        version = cache.get("slab_masters_cache_version", 1)
        cache.set("slab_masters_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Slab master updated successfully",
            "data": SlabMasterListSerializer(obj).data
        })
    return Response({
        "status": "error",
        "message": "Slab master update failed",
        "data": serializer.errors
    }, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def slab_master_detail(request, pk):
    try:
        obj = SlabMaster.objects.get(pk=pk)
    except SlabMaster.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Slab master not found",
            "data": None
        }, status=404)
    return Response({
        "status": "ok",
        "message": "Slab master fetched successfully",
        "data": SlabMasterListSerializer(obj).data
    })

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_slab_master(request, pk):
    try:
        obj = SlabMaster.objects.get(pk=pk)
    except SlabMaster.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Slab master not found",
            "data": None
        }, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    # Clear cache for slab masters
    cache.delete_pattern("slab_masters_*")
    version = cache.get("slab_masters_cache_version", 1)
    cache.set("slab_masters_cache_version", version + 1)

    message = "Slab master activated successfully" if obj.is_active else "Slab master deactivated successfully"
    return Response({
        "status": "ok",
        "message": message,
        "data": None
    })

# =========================
# PRODUCT GROUP VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_product_group(request):
    serializer = ProductGroupUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("product_groups_*")
        version = cache.get("product_groups_cache_version", 1)
        cache.set("product_groups_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Product group created successfully",
            "data": ProductGroupListSerializer(obj).data
        }, status=201)
    return Response({
        "status": "error",
        "message": "Product group creation failed",
        "data": serializer.errors
    }, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_product_groups(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"product_groups_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('product_groups_cache_version', 1)
    versioned_key = f"product_groups_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Product groups fetched successfully (cached)",
            "data": cached
        })

    queryset = ProductGroup.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(product_group_name__icontains=search_query) |
            Q(product_group_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(product_group_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = ProductGroupListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Product groups fetched successfully",
        "data": response_data
    })

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_product_group(request, pk):
    try:
        obj = ProductGroup.objects.get(pk=pk)
    except ProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "Product group not found"}, status=404)

    serializer = ProductGroupUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("product_groups_*")
        version = cache.get("product_groups_cache_version", 1)
        cache.set("product_groups_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Product group updated successfully",
            "data": ProductGroupListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def product_group_detail(request, pk):
    try:
        obj = ProductGroup.objects.get(pk=pk)
    except ProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "Product group not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Product group fetched successfully",
        "data": ProductGroupListSerializer(obj).data
    })

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_product_group(request, pk):
    try:
        obj = ProductGroup.objects.get(pk=pk)
    except ProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "Product group not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("product_groups_*")
    version = cache.get("product_groups_cache_version", 1)
    cache.set("product_groups_cache_version", version + 1)

    message = "Product group activated" if obj.is_active else "Product group deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# PACKING VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_packing(request):
    serializer = PackingUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("packings_*")
        version = cache.get("packings_cache_version", 1)
        cache.set("packings_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Packing created successfully",
            "data": PackingListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_packings(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"packings_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('packings_cache_version', 1)
    versioned_key = f"packings_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Packings fetched successfully (cached)", "data": cached})

    queryset = Packing.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(packing_name__icontains=search_query) |
            Q(packing_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(packing_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = PackingListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Packings fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_packing(request, pk):
    try:
        obj = Packing.objects.get(pk=pk)
    except Packing.DoesNotExist:
        return Response({"status": "error", "message": "Packing not found"}, status=404)

    serializer = PackingUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("packings_*")
        version = cache.get("packings_cache_version", 1)
        cache.set("packings_cache_version", version + 1)
        return Response({"status": "ok", "message": "Packing updated successfully", "data": PackingListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def packing_detail(request, pk):
    try:
        obj = Packing.objects.get(pk=pk)
    except Packing.DoesNotExist:
        return Response({"status": "error", "message": "Packing not found"}, status=404)
    return Response({"status": "ok", "message": "Packing fetched successfully", "data": PackingListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_packing(request, pk):
    try:
        obj = Packing.objects.get(pk=pk)
    except Packing.DoesNotExist:
        return Response({"status": "error", "message": "Packing not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("packings_*")
    version = cache.get("packings_cache_version", 1)
    cache.set("packings_cache_version", version + 1)

    message = "Packing activated" if obj.is_active else "Packing deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# MASTER REASON VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_master_reason(request):
    serializer = MasterReasonUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("master_reasons_*")
        version = cache.get("master_reasons_cache_version", 1)
        cache.set("master_reasons_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "MasterReason created successfully",
            "data": MasterReasonListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_master_reasons(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"master_reasons_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('master_reasons_cache_version', 1)
    versioned_key = f"master_reasons_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "MasterReasons fetched successfully (cached)", "data": cached})

    queryset = MasterReason.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(reason_name__icontains=search_query) |
            Q(reason_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(reason_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = MasterReasonListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "MasterReasons fetched successfully", "data": response_data})


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_master_reason(request, pk):
    try:
        obj = MasterReason.objects.get(pk=pk)
    except MasterReason.DoesNotExist:
        return Response({"status": "error", "message": "MasterReason not found"}, status=404)

    serializer = MasterReasonUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("master_reasons_*")
        version = cache.get("master_reasons_cache_version", 1)
        cache.set("master_reasons_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "MasterReason updated successfully",
            "data": MasterReasonListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def master_reason_detail(request, pk):
    try:
        obj = MasterReason.objects.get(pk=pk)
    except MasterReason.DoesNotExist:
        return Response({"status": "error", "message": "MasterReason not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "MasterReason fetched successfully",
        "data": MasterReasonListSerializer(obj).data
    })


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_master_reason(request, pk):
    try:
        obj = MasterReason.objects.get(pk=pk)
    except MasterReason.DoesNotExist:
        return Response({"status": "error", "message": "MasterReason not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("master_reasons_*")
    version = cache.get("master_reasons_cache_version", 1)
    cache.set("master_reasons_cache_version", version + 1)

    message = "MasterReason activated" if obj.is_active else "MasterReason deactivated"
    return Response({"status": "ok", "message": message})


# =========================
# MARGIN MATRIX VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_margin_matrix(request):
    serializer = MarginMatrixUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("margin_matrices_*")
        version = cache.get("margin_matrices_cache_version", 1)
        cache.set("margin_matrices_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Margin matrix created successfully",
            "data": MarginMatrixListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_margin_matrices(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"margin_matrices_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('margin_matrices_cache_version', 1)
    versioned_key = f"margin_matrices_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Margin matrices fetched successfully (cached)", "data": cached})

    queryset = MarginMatrix.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(code__icontains=search_query) | Q(description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = MarginMatrixListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Margin matrices fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_margin_matrix(request, pk):
    try:
        obj = MarginMatrix.objects.get(pk=pk)
    except MarginMatrix.DoesNotExist:
        return Response({"status": "error", "message": "Margin matrix not found"}, status=404)

    serializer = MarginMatrixUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("margin_matrices_*")
        version = cache.get("margin_matrices_cache_version", 1)
        cache.set("margin_matrices_cache_version", version + 1)
        return Response({"status": "ok", "message": "Margin matrix updated successfully", "data": MarginMatrixListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def margin_matrix_detail(request, pk):
    try:
        obj = MarginMatrix.objects.get(pk=pk)
    except MarginMatrix.DoesNotExist:
        return Response({"status": "error", "message": "Margin matrix not found"}, status=404)
    return Response({"status": "ok", "message": "Margin matrix fetched successfully", "data": MarginMatrixListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_margin_matrix(request, pk):
    try:
        obj = MarginMatrix.objects.get(pk=pk)
    except MarginMatrix.DoesNotExist:
        return Response({"status": "error", "message": "Margin matrix not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    # Clear cache for margin matrices
    cache.delete_pattern("margin_matrices_*")
    version = cache.get("margin_matrices_cache_version", 1)
    cache.set("margin_matrices_cache_version", version + 1)

    message = "Margin matrix activated" if obj.is_active else "Margin matrix deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# RACK MASTER VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_rack_master(request):
    serializer = RackMasterUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("rack_masters_*")
        version = cache.get("rack_masters_cache_version", 1)
        cache.set("rack_masters_cache_version", version + 1)
        return Response({"status": "ok", "message": "Rack master created successfully", "data": RackMasterListSerializer(obj).data}, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_rack_masters(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"rack_masters_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('rack_masters_cache_version', 1)
    versioned_key = f"rack_masters_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Rack masters fetched successfully (cached)", "data": cached})

    queryset = RackMaster.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(rack_code__icontains=search_query) | Q(rack_description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(rack_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RackMasterListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Rack masters fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_rack_master(request, pk):
    try:
        obj = RackMaster.objects.get(pk=pk)
    except RackMaster.DoesNotExist:
        return Response({"status": "error", "message": "Rack master not found"}, status=404)

    serializer = RackMasterUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("rack_masters_*")
        version = cache.get("rack_masters_cache_version", 1)
        cache.set("rack_masters_cache_version", version + 1)
        return Response({"status": "ok", "message": "Rack master updated successfully", "data": RackMasterListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def rack_master_detail(request, pk):
    try:
        obj = RackMaster.objects.get(pk=pk)
    except RackMaster.DoesNotExist:
        return Response({"status": "error", "message": "Rack master not found"}, status=404)
    return Response({"status": "ok", "message": "Rack master fetched successfully", "data": RackMasterListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_rack_master(request, pk):
    try:
        obj = RackMaster.objects.get(pk=pk)
    except RackMaster.DoesNotExist:
        return Response({"status": "error", "message": "Rack master not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("rack_masters_*")
    version = cache.get("rack_masters_cache_version", 1)
    cache.set("rack_masters_cache_version", version + 1)

    message = "Rack master activated" if obj.is_active else "Rack master deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# LOCATION VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_location(request):
    serializer = LocationUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("locations_*")
        version = cache.get("locations_cache_version", 1)
        cache.set("locations_cache_version", version + 1)
        return Response({"status": "ok", "message": "Location created successfully", "data": LocationListSerializer(obj).data}, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_locations(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"locations_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('locations_cache_version', 1)
    versioned_key = f"locations_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Locations fetched successfully (cached)", "data": cached})

    queryset = Location.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(location_id__icontains=search_query) | Q(description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(location_id__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = LocationListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Locations fetched successfully", "data": response_data})

@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_location(request, pk):
    try:
        obj = Location.objects.get(pk=pk)
    except Location.DoesNotExist:
        return Response({"status": "error", "message": "Location not found"}, status=404)

    serializer = LocationUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("locations_*")
        version = cache.get("locations_cache_version", 1)
        cache.set("locations_cache_version", version + 1)
        return Response({"status": "ok", "message": "Location updated successfully", "data": LocationListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def location_detail(request, pk):
    try:
        obj = Location.objects.get(pk=pk)
    except Location.DoesNotExist:
        return Response({"status": "error", "message": "Location not found"}, status=404)
    return Response({"status": "ok", "message": "Location fetched successfully", "data": LocationListSerializer(obj).data})

@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_location(request, pk):
    try:
        obj = Location.objects.get(pk=pk)
    except Location.DoesNotExist:
        return Response({"status": "error", "message": "Location not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("locations_*")
    version = cache.get("locations_cache_version", 1)
    cache.set("locations_cache_version", version + 1)

    message = "Location activated" if obj.is_active else "Location deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# INDENT PRODUCT GROUP VIEWS
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_indent_product_group(request):
    serializer = IndentProductGroupUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("indent_product_groups_*")
        version = cache.get("indent_product_groups_cache_version", 1)
        cache.set("indent_product_groups_cache_version", version + 1)
        return Response({"status": "ok", "message": "Indent product group created", "data": IndentProductGroupListSerializer(obj).data}, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_indent_product_groups(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"indent_product_groups_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('indent_product_groups_cache_version', 1)
    versioned_key = f"indent_product_groups_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Indent product groups fetched (cached)", "data": cached})

    queryset = IndentProductGroup.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(indent_product_code__icontains=search_query) | Q(indent_product_name__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(indent_product_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = IndentProductGroupListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Indent product groups fetched", "data": response_data})

@api_view(['PUT', 'PATCH'])
def update_indent_product_group(request, pk):
    try:
        obj = IndentProductGroup.objects.get(pk=pk)
    except IndentProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "Indent product group not found"}, status=404)

    serializer = IndentProductGroupUpsertSerializer(obj, data=request.data, partial=(request.method=='PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("indent_product_groups_*")
        version = cache.get("indent_product_groups_cache_version", 1)
        cache.set("indent_product_groups_cache_version", version + 1)
        return Response({"status": "ok", "message": "Indent product group updated", "data": IndentProductGroupListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([BurstRateThrottle])
def indent_product_group_detail(request, pk):
    try:
        obj = IndentProductGroup.objects.get(pk=pk)
    except IndentProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "IndentProductGroup not found"}, status=404)
    serializer = IndentProductGroupListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['DELETE'])
def deactivate_indent_product_group(request, pk):
    try:
        obj = IndentProductGroup.objects.get(pk=pk)
    except IndentProductGroup.DoesNotExist:
        return Response({"status": "error", "message": "Indent product group not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("indent_product_groups_*")
    version = cache.get("indent_product_groups_cache_version", 1)
    cache.set("indent_product_groups_cache_version", version + 1)

    message = "Activated" if obj.is_active else "Deactivated"
    return Response({"status": "ok", "message": f"Indent product group {message}"})

# =========================
# HSN CRUD
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_hsn(request):
    serializer = HSNUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("hsn_*")
        version = cache.get("hsn_cache_version", 1)
        cache.set("hsn_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "HSN created successfully",
            "data": HSNListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_hsns(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"hsn_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('hsn_cache_version', 1)
    versioned_key = f"hsn_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "HSNs fetched successfully (cached)", "data": cached})

    queryset = HSN.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(hsn_code__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(hsn_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = HSNListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "HSNs fetched successfully", "data": response_data})


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_hsn(request, pk):
    try:
        obj = HSN.objects.get(pk=pk)
    except HSN.DoesNotExist:
        return Response({"status": "error", "message": "HSN not found"}, status=404)

    serializer = HSNUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("hsn_*")
        version = cache.get("hsn_cache_version", 1)
        cache.set("hsn_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "HSN updated successfully",
            "data": HSNListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def hsn_detail(request, pk):
    try:
        obj = HSN.objects.get(pk=pk)
    except HSN.DoesNotExist:
        return Response({"status": "error", "message": "HSN not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "HSN fetched successfully",
        "data": HSNListSerializer(obj).data
    })


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_hsn(request, pk):
    try:
        obj = HSN.objects.get(pk=pk)
    except HSN.DoesNotExist:
        return Response({"status": "error", "message": "HSN not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("hsn_*")
    version = cache.get("hsn_cache_version", 1)
    cache.set("hsn_cache_version", version + 1)

    message = "HSN activated" if obj.is_active else "HSN deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# STORE CLUSTER CRUD
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_store_cluster(request):
    serializer = StoreClusterUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("store_cluster_*")
        version = cache.get("store_cluster_cache_version", 1)
        cache.set("store_cluster_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Store Cluster created successfully",
            "data": StoreClusterListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_store_clusters(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"store_clusters_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('store_cluster_cache_version', 1)
    versioned_key = f"store_clusters_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Store Clusters fetched successfully (cached)", "data": cached})

    queryset = StoreCluster.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(cluster_name__icontains=search_query) |
            Q(cluster_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(cluster_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = StoreClusterListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Store Clusters fetched successfully", "data": response_data})


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_store_cluster(request, pk):
    try:
        obj = StoreCluster.objects.get(pk=pk)
    except StoreCluster.DoesNotExist:
        return Response({"status": "error", "message": "Store Cluster not found"}, status=404)

    serializer = StoreClusterUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("store_cluster_*")
        version = cache.get("store_cluster_cache_version", 1)
        cache.set("store_cluster_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Store Cluster updated successfully",
            "data": StoreClusterListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def store_cluster_detail(request, pk):
    try:
        obj = StoreCluster.objects.get(pk=pk)
    except StoreCluster.DoesNotExist:
        return Response({"status": "error", "message": "Store Cluster not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Store Cluster fetched successfully",
        "data": StoreClusterListSerializer(obj).data
    })


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_store_cluster(request, pk):
    try:
        obj = StoreCluster.objects.get(pk=pk)
    except StoreCluster.DoesNotExist:
        return Response({"status": "error", "message": "Store Cluster not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("store_cluster_*")
    version = cache.get("store_cluster_cache_version", 1)
    cache.set("store_cluster_cache_version", version + 1)

    message = "Store Cluster activated" if obj.is_active else "Store Cluster deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# EXCISE DUTY CRUD
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_excise_duty(request):
    serializer = ExciseDutyUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("excise_duty_*")
        version = cache.get("excise_duty_cache_version", 1)
        cache.set("excise_duty_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Excise Duty created successfully",
            "data": ExciseDutyListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def list_excise_duties(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"excise_duties_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('excise_duty_cache_version', 1)
    versioned_key = f"excise_duties_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Excise Duties fetched successfully (cached)", "data": cached})

    queryset = ExciseDuty.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(duty_name__icontains=search_query) |
            Q(duty_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(duty_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = ExciseDutyListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Excise Duties fetched successfully", "data": response_data})


@api_view(['PUT', 'PATCH'])
@throttle_classes([UpdateRateThrottle])
def update_excise_duty(request, pk):
    try:
        obj = ExciseDuty.objects.get(pk=pk)
    except ExciseDuty.DoesNotExist:
        return Response({"status": "error", "message": "Excise Duty not found"}, status=404)

    serializer = ExciseDutyUpsertSerializer(obj, data=request.data, partial=(request.method == 'PATCH'))
    if serializer.is_valid():
        serializer.save()
        cache.delete_pattern("excise_duty_*")
        version = cache.get("excise_duty_cache_version", 1)
        cache.set("excise_duty_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Excise Duty updated successfully",
            "data": ExciseDutyListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
@throttle_classes([SustainedRateThrottle])
def excise_duty_detail(request, pk):
    try:
        obj = ExciseDuty.objects.get(pk=pk)
    except ExciseDuty.DoesNotExist:
        return Response({"status": "error", "message": "Excise Duty not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Excise Duty fetched successfully",
        "data": ExciseDutyListSerializer(obj).data
    })


@api_view(['DELETE'])
@throttle_classes([DeleteRateThrottle])
def deactivate_excise_duty(request, pk):
    try:
        obj = ExciseDuty.objects.get(pk=pk)
    except ExciseDuty.DoesNotExist:
        return Response({"status": "error", "message": "Excise Duty not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])

    cache.delete_pattern("excise_duty_*")
    version = cache.get("excise_duty_cache_version", 1)
    cache.set("excise_duty_cache_version", version + 1)

    message = "Excise Duty activated" if obj.is_active else "Excise Duty deactivated"
    return Response({"status": "ok", "message": message})

# =========================
# DOSAGE CRUD
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_dosage(request):
    serializer = DosageUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("dosages_*")
        version = cache.get("dosages_cache_version", 1)
        cache.set("dosages_cache_version", version + 1)
        return Response({"status": "ok", "data": DosageListSerializer(obj).data}, status=201)
    return Response({"status": "error", "errors": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([BurstRateThrottle])
def list_dosages(request):
    version = cache.get("dosages_cache_version", 1)
    cache_key = f"dosages_list_v{version}"
    data = cache.get(cache_key)
    if not data:
        queryset = Dosage.objects.filter(is_active=True)
        serializer = DosageListSerializer(queryset, many=True)
        data = serializer.data
        cache.set(cache_key, data, timeout=None)
    return Response({"status": "ok", "data": data})

@api_view(['GET'])
@throttle_classes([BurstRateThrottle])
def dosage_detail(request, pk):
    try:
        obj = Dosage.objects.get(pk=pk, is_active=True)
    except Dosage.DoesNotExist:
        return Response({"status": "error", "message": "Dosage not found"}, status=404)
    serializer = DosageListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
@throttle_classes([BurstRateThrottle])
def update_dosage(request, pk):
    try:
        obj = Dosage.objects.get(pk=pk, is_active=True)
    except Dosage.DoesNotExist:
        return Response({"status": "error", "message": "Dosage not found"}, status=404)
    
    serializer = DosageUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("dosages_*")
        version = cache.get("dosages_cache_version", 1)
        cache.set("dosages_cache_version", version + 1)
        return Response({"status": "ok", "data": DosageListSerializer(obj).data})
    return Response({"status": "error", "errors": serializer.errors}, status=400)

@api_view(['PATCH'])
@throttle_classes([BurstRateThrottle])
def deactivate_dosage(request, pk):
    try:
        obj = Dosage.objects.get(pk=pk, is_active=True)
    except Dosage.DoesNotExist:
        return Response({"status": "error", "message": "Dosage not found"}, status=404)
    
    obj.is_active = False
    obj.save(update_fields=['is_active'])
    
    cache.delete_pattern("dosages_*")
    version = cache.get("dosages_cache_version", 1)
    cache.set("dosages_cache_version", version + 1)

    return Response({"status": "ok", "message": "Dosage deactivated"})

# =========================
# DESIGNATION CRUD
# =========================

@api_view(['POST'])
@throttle_classes([BurstRateThrottle])
def create_designation(request):
    serializer = DesignationUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("designations_*")
        version = cache.get("designations_cache_version", 1)
        cache.set("designations_cache_version", version + 1)
        return Response({"status": "ok", "data": DesignationListSerializer(obj).data}, status=201)
    return Response({"status": "error", "errors": serializer.errors}, status=400)

@api_view(['GET'])
@throttle_classes([BurstRateThrottle])
def list_designations(request):
    version = cache.get("designations_cache_version", 1)
    cache_key = f"designations_list_v{version}"
    data = cache.get(cache_key)
    if not data:
        queryset = Designation.objects.filter(is_active=True)
        serializer = DesignationListSerializer(queryset, many=True)
        data = serializer.data
        cache.set(cache_key, data, timeout=None)
    return Response({"status": "ok", "data": data})

@api_view(['GET'])
@throttle_classes([BurstRateThrottle])
def designation_detail(request, pk):
    try:
        obj = Designation.objects.get(pk=pk, is_active=True)
    except Designation.DoesNotExist:
        return Response({"status": "error", "message": "Designation not found"}, status=404)
    serializer = DesignationListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
@throttle_classes([BurstRateThrottle])
def update_designation(request, pk):
    try:
        obj = Designation.objects.get(pk=pk, is_active=True)
    except Designation.DoesNotExist:
        return Response({"status": "error", "message": "Designation not found"}, status=404)
    
    serializer = DesignationUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("designations_*")
        version = cache.get("designations_cache_version", 1)
        cache.set("designations_cache_version", version + 1)
        return Response({"status": "ok", "data": DesignationListSerializer(obj).data})
    return Response({"status": "error", "errors": serializer.errors}, status=400)

@api_view(['PATCH'])
@throttle_classes([BurstRateThrottle])
def deactivate_designation(request, pk):
    try:
        obj = Designation.objects.get(pk=pk, is_active=True)
    except Designation.DoesNotExist:
        return Response({"status": "error", "message": "Designation not found"}, status=404)
    
    obj.is_active = False
    obj.save(update_fields=['is_active'])
    
    cache.delete_pattern("designations_*")
    version = cache.get("designations_cache_version", 1)
    cache.set("designations_cache_version", version + 1)

    return Response({"status": "ok", "message": "Designation deactivated"})

# =========================
# DELIVERY SLAB VIEWS
# =========================

@api_view(['POST'])
def create_delivery_slab(request):
    serializer = DeliverySlabUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("delivery_slabs_*")
        version = cache.get("delivery_slabs_cache_version", 1)
        cache.set("delivery_slabs_cache_version", version + 1)
        return Response({
            "status": "ok", 
            "message": "Delivery Slab created", 
            "data": DeliverySlabListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_delivery_slabs(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"delivery_slabs_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('delivery_slabs_cache_version', 1)
    versioned_key = f"delivery_slabs_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Delivery Slabs fetched (cached)", "data": cached})

    queryset = DeliverySlab.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(delivery_slab_code__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(delivery_slab_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = DeliverySlabListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Delivery Slabs fetched", "data": response_data})

@api_view(['GET'])
def delivery_slab_detail(request, pk):
    try:
        obj = DeliverySlab.objects.get(pk=pk, is_active=True)
    except DeliverySlab.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Slab not found"}, status=404)
    serializer = DeliverySlabListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
def update_delivery_slab(request):
    try:
        obj = DeliverySlab.objects.get(pk=request.data.get('id'), is_active=True)
    except DeliverySlab.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Slab not found"}, status=404)

    serializer = DeliverySlabUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("delivery_slabs_*")
        version = cache.get("delivery_slabs_cache_version", 1)
        cache.set("delivery_slabs_cache_version", version + 1)
        return Response({"status": "ok", "data": DeliverySlabListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['PATCH'])
def deactivate_delivery_slab(request, pk):
    try:
        obj = DeliverySlab.objects.get(pk=pk, is_active=True)
    except DeliverySlab.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Slab not found"}, status=404)

    obj.is_active = False
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("delivery_slabs_*")
    version = cache.get("delivery_slabs_cache_version", 1)
    cache.set("delivery_slabs_cache_version", version + 1)

    return Response({"status": "ok", "message": "Delivery Slab deactivated"})

# =========================
# CURRENCY VIEWS
# =========================

@api_view(['POST'])
def create_currency(request):
    serializer = CurrencyUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("currencies_*")
        version = cache.get("currencies_cache_version", 1)
        cache.set("currencies_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Currency created",
            "data": CurrencyListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_currencies(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"currencies_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('currencies_cache_version', 1)
    versioned_key = f"currencies_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Currencies fetched (cached)", "data": cached})

    queryset = Currency.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(currency_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(short_description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(currency_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CurrencyListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Currencies fetched", "data": response_data})

@api_view(['GET'])
def currency_detail(request, pk):
    try:
        obj = Currency.objects.get(pk=pk, is_active=True)
    except Currency.DoesNotExist:
        return Response({"status": "error", "message": "Currency not found"}, status=404)
    serializer = CurrencyListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
def update_currency(request):
    try:
        obj = Currency.objects.get(pk=request.data.get('id'), is_active=True)
    except Currency.DoesNotExist:
        return Response({"status": "error", "message": "Currency not found"}, status=404)

    serializer = CurrencyUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("currencies_*")
        version = cache.get("currencies_cache_version", 1)
        cache.set("currencies_cache_version", version + 1)
        return Response({"status": "ok", "data": CurrencyListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['PATCH'])
def deactivate_currency(request, pk):
    try:
        obj = Currency.objects.get(pk=pk, is_active=True)
    except Currency.DoesNotExist:
        return Response({"status": "error", "message": "Currency not found"}, status=404)

    obj.is_active = False
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("currencies_*")
    version = cache.get("currencies_cache_version", 1)
    cache.set("currencies_cache_version", version + 1)

    return Response({"status": "ok", "message": "Currency deactivated"})

# =========================
# BRAND VIEWS
# =========================

@api_view(['POST'])
def create_brand(request):
    serializer = BrandUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("brands_*")
        version = cache.get("brands_cache_version", 1)
        cache.set("brands_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Brand created",
            "data": BrandListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_brands(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"brands_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('brands_cache_version', 1)
    versioned_key = f"brands_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Brands fetched (cached)", "data": cached})

    queryset = Brand.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(brand_code__icontains=search_query) |
            Q(brand_name__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(brand_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = BrandListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Brands fetched", "data": response_data})

@api_view(['GET'])
def brand_detail(request, pk):
    try:
        obj = Brand.objects.get(pk=pk, is_active=True)
    except Brand.DoesNotExist:
        return Response({"status": "error", "message": "Brand not found"}, status=404)
    serializer = BrandListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
def update_brand(request):
    try:
        obj = Brand.objects.get(pk=request.data.get('id'), is_active=True)
    except Brand.DoesNotExist:
        return Response({"status": "error", "message": "Brand not found"}, status=404)

    serializer = BrandUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("brands_*")
        version = cache.get("brands_cache_version", 1)
        cache.set("brands_cache_version", version + 1)
        return Response({"status": "ok", "data": BrandListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['PATCH'])
def deactivate_brand(request, pk):
    try:
        obj = Brand.objects.get(pk=pk, is_active=True)
    except Brand.DoesNotExist:
        return Response({"status": "error", "message": "Brand not found"}, status=404)

    obj.is_active = False
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("brands_*")
    version = cache.get("brands_cache_version", 1)
    cache.set("brands_cache_version", version + 1)

    return Response({"status": "ok", "message": "Brand deactivated"})

# =========================
# CREDIT DEBIT MASTER VIEWS
# =========================

@api_view(['POST'])
def create_credit_debit(request):
    serializer = CreditDebitMasterUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("creditdebits_*")
        version = cache.get("creditdebits_cache_version", 1)
        cache.set("creditdebits_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Credit/Debit master created",
            "data": CreditDebitMasterListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_credit_debits(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"creditdebits_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('creditdebits_cache_version', 1)
    versioned_key = f"creditdebits_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({"status": "ok", "message": "Credit/Debit masters fetched (cached)", "data": cached})

    queryset = CreditDebitMaster.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(credit_debit_id__icontains=search_query) |
            Q(narration__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(credit_debit_id__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CreditDebitMasterListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({"status": "ok", "message": "Credit/Debit masters fetched", "data": response_data})

@api_view(['GET'])
def credit_debit_detail(request, pk):
    try:
        obj = CreditDebitMaster.objects.get(pk=pk, is_active=True)
    except CreditDebitMaster.DoesNotExist:
        return Response({"status": "error", "message": "Credit/Debit master not found"}, status=404)
    serializer = CreditDebitMasterListSerializer(obj)
    return Response({"status": "ok", "data": serializer.data})

@api_view(['PATCH'])
def update_credit_debit(request):
    try:
        obj = CreditDebitMaster.objects.get(pk=request.data.get('id'), is_active=True)
    except CreditDebitMaster.DoesNotExist:
        return Response({"status": "error", "message": "Credit/Debit master not found"}, status=404)

    serializer = CreditDebitMasterUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("creditdebits_*")
        version = cache.get("creditdebits_cache_version", 1)
        cache.set("creditdebits_cache_version", version + 1)
        return Response({"status": "ok", "data": CreditDebitMasterListSerializer(obj).data})
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['PATCH'])
def deactivate_credit_debit(request, pk):
    try:
        obj = CreditDebitMaster.objects.get(pk=pk, is_active=True)
    except CreditDebitMaster.DoesNotExist:
        return Response({"status": "error", "message": "Credit/Debit master not found"}, status=404)

    obj.is_active = False
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("creditdebits_*")
    version = cache.get("creditdebits_cache_version", 1)
    cache.set("creditdebits_cache_version", version + 1)

    return Response({"status": "ok", "message": "Credit/Debit master deactivated"})

# =========================
# CARD TYPE VIEWS
# =========================

@api_view(['POST'])
def create_card_type(request):
    serializer = CardTypeUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("cardtypes_*")
        version = cache.get("cardtypes_cache_version", 1)
        cache.set("cardtypes_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Card type created",
            "data": CardTypeListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_card_types(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"cardtypes_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('cardtypes_cache_version', 1)
    versioned_key = f"cardtypes_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Card types fetched (cached)",
            "data": cached
        })

    queryset = CardType.objects.all()
    if search_query:
        queryset = queryset.filter(Q(card_type__icontains=search_query) | Q(description__icontains=search_query))
    if char_filter:
        queryset = queryset.filter(card_type__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CardTypeListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Card types fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_card_type(request):
    obj_id = request.data.get('id')
    if not obj_id:
        return Response({"status": "error", "message": "ID is required"}, status=400)

    try:
        obj = CardType.objects.get(id=obj_id, is_active=True)
    except CardType.DoesNotExist:
        return Response({"status": "error", "message": "Card type not found"}, status=404)

    serializer = CardTypeUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("cardtypes_*")
        version = cache.get("cardtypes_cache_version", 1)
        cache.set("cardtypes_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Card type updated",
            "data": CardTypeListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def card_type_detail(request, pk):
    try:
        obj = CardType.objects.get(pk=pk, is_active=True)
    except CardType.DoesNotExist:
        return Response({"status": "error", "message": "Card type not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Card type fetched",
        "data": CardTypeListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_card_type(request, pk):
    try:
        obj = CardType.objects.get(pk=pk)
    except CardType.DoesNotExist:
        return Response({"status": "error", "message": "Card type not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("cardtypes_*")
    version = cache.get("cardtypes_cache_version", 1)
    cache.set("cardtypes_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Card type {status_text}"})

# =========================
# COUPON VIEWS
# =========================

@api_view(['POST'])
def create_coupon(request):
    serializer = CouponUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("coupons_*")
        version = cache.get("coupons_cache_version", 1)
        cache.set("coupons_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Coupon created",
            "data": CouponListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_coupons(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"coupons_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('coupons_cache_version', 1)
    versioned_key = f"coupons_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Coupons fetched (cached)",
            "data": cached
        })

    queryset = Coupon.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(coupon_type__icontains=search_query) | Q(coupon_description__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(coupon_type__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CouponListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Coupons fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_coupon(request):
    obj_id = request.data.get('id')
    if not obj_id:
        return Response({"status": "error", "message": "ID is required"}, status=400)

    try:
        obj = Coupon.objects.get(id=obj_id, is_active=True)
    except Coupon.DoesNotExist:
        return Response({"status": "error", "message": "Coupon not found"}, status=404)

    serializer = CouponUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("coupons_*")
        version = cache.get("coupons_cache_version", 1)
        cache.set("coupons_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Coupon updated",
            "data": CouponListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def coupon_detail(request, pk):
    try:
        obj = Coupon.objects.get(pk=pk, is_active=True)
    except Coupon.DoesNotExist:
        return Response({"status": "error", "message": "Coupon not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Coupon fetched",
        "data": CouponListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_coupon(request, pk):
    try:
        obj = Coupon.objects.get(pk=pk)
    except Coupon.DoesNotExist:
        return Response({"status": "error", "message": "Coupon not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("coupons_*")
    version = cache.get("coupons_cache_version", 1)
    cache.set("coupons_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Coupon {status_text}"})

# =========================
# DELIVERY TYPE VIEWS
# =========================

@api_view(['POST'])
def create_delivery_type(request):
    serializer = DeliveryTypeUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("delivery_types_*")
        version = cache.get("delivery_types_cache_version", 1)
        cache.set("delivery_types_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Delivery Type created",
            "data": DeliveryTypeListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_delivery_types(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"delivery_types_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('delivery_types_cache_version', 1)
    versioned_key = f"delivery_types_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Delivery Types fetched (cached)",
            "data": cached
        })

    queryset = DeliveryType.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(delivery_code__icontains=search_query) | Q(delivery_name__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(delivery_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = DeliveryTypeListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Delivery Types fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_delivery_type(request):
    obj_id = request.data.get('id')
    if not obj_id:
        return Response({"status": "error", "message": "ID is required"}, status=400)

    try:
        obj = DeliveryType.objects.get(id=obj_id, is_active=True)
    except DeliveryType.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Type not found"}, status=404)

    serializer = DeliveryTypeUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("delivery_types_*")
        version = cache.get("delivery_types_cache_version", 1)
        cache.set("delivery_types_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Delivery Type updated",
            "data": DeliveryTypeListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def delivery_type_detail(request, pk):
    try:
        obj = DeliveryType.objects.get(pk=pk, is_active=True)
    except DeliveryType.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Type not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Delivery Type fetched",
        "data": DeliveryTypeListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_delivery_type(request, pk):
    try:
        obj = DeliveryType.objects.get(pk=pk)
    except DeliveryType.DoesNotExist:
        return Response({"status": "error", "message": "Delivery Type not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("delivery_types_*")
    version = cache.get("delivery_types_cache_version", 1)
    cache.set("delivery_types_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Delivery Type {status_text}"})

# =========================
# OTHER PAYMENT MODE VIEWS
# =========================

@api_view(['POST'])
def create_other_payment_mode(request):
    serializer = OtherPaymentModeUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("other_payment_modes_*")
        version = cache.get("other_payment_modes_cache_version", 1)
        cache.set("other_payment_modes_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Other Payment Mode created",
            "data": OtherPaymentModeListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)


@api_view(['GET'])
def list_other_payment_modes(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"other_payment_modes_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('other_payment_modes_cache_version', 1)
    versioned_key = f"other_payment_modes_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Other Payment Modes fetched (cached)",
            "data": cached
        })

    queryset = OtherPaymentMode.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(payment_mode_code__icontains=search_query) |
            Q(payment_mode_name__icontains=search_query) |
            Q(alternate_code__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(payment_mode_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = OtherPaymentModeListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Other Payment Modes fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_other_payment_mode(request, pk):
    try:
        obj = OtherPaymentMode.objects.get(pk=pk, is_active=True)
    except OtherPaymentMode.DoesNotExist:
        return Response({"status": "error", "message": "Other Payment Mode not found"}, status=404)

    serializer = OtherPaymentModeUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("other_payment_modes_*")
        version = cache.get("other_payment_modes_cache_version", 1)
        cache.set("other_payment_modes_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Other Payment Mode updated",
            "data": OtherPaymentModeListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def other_payment_mode_detail(request, pk):
    try:
        obj = OtherPaymentMode.objects.get(pk=pk, is_active=True)
    except OtherPaymentMode.DoesNotExist:
        return Response({"status": "error", "message": "Other Payment Mode not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Other Payment Mode fetched",
        "data": OtherPaymentModeListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_other_payment_mode(request, pk):
    try:
        obj = OtherPaymentMode.objects.get(pk=pk)
    except OtherPaymentMode.DoesNotExist:
        return Response({"status": "error", "message": "Other Payment Mode not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("other_payment_modes_*")
    version = cache.get("other_payment_modes_cache_version", 1)
    cache.set("other_payment_modes_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Other Payment Mode {status_text}"})

# =========================
# EMAIL VIEWS
# =========================

@api_view(['POST'])
def create_email(request):
    serializer = EmailUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("emails_*")
        version = cache.get("emails_cache_version", 1)
        cache.set("emails_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Email created",
            "data": EmailListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_emails(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"emails_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('emails_cache_version', 1)
    versioned_key = f"emails_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Emails fetched (cached)",
            "data": cached
        })

    queryset = Email.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(mail_id__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(mail_id__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = EmailListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Emails fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_email(request, pk):
    try:
        obj = Email.objects.get(pk=pk, is_active=True)
    except Email.DoesNotExist:
        return Response({"status": "error", "message": "Email not found"}, status=404)

    serializer = EmailUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("emails_*")
        version = cache.get("emails_cache_version", 1)
        cache.set("emails_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Email updated",
            "data": EmailListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def email_detail(request, pk):
    try:
        obj = Email.objects.get(pk=pk, is_active=True)
    except Email.DoesNotExist:
        return Response({"status": "error", "message": "Email not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Email fetched",
        "data": EmailListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_email(request, pk):
    try:
        obj = Email.objects.get(pk=pk)
    except Email.DoesNotExist:
        return Response({"status": "error", "message": "Email not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("emails_*")
    version = cache.get("emails_cache_version", 1)
    cache.set("emails_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Email {status_text}"})

# =========================
# COUNTRY VIEWS
# =========================

@api_view(['POST'])
def create_country(request):
    serializer = CountryUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("countries_*")
        version = cache.get("countries_cache_version", 1)
        cache.set("countries_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Country created",
            "data": CountryListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_countries(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"countries_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('countries_cache_version', 1)
    versioned_key = f"countries_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Countries fetched (cached)",
            "data": cached
        })

    queryset = Country.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(country_code__icontains=search_query) |
            Q(country_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(country_name__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CountryListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Countries fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_country(request, pk):
    try:
        obj = Country.objects.get(pk=pk, is_active=True)
    except Country.DoesNotExist:
        return Response({"status": "error", "message": "Country not found"}, status=404)

    serializer = CountryUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("countries_*")
        version = cache.get("countries_cache_version", 1)
        cache.set("countries_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Country updated",
            "data": CountryListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def country_detail(request, pk):
    try:
        obj = Country.objects.get(pk=pk, is_active=True)
    except Country.DoesNotExist:
        return Response({"status": "error", "message": "Country not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Country fetched",
        "data": CountryListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_country(request, pk):
    try:
        obj = Country.objects.get(pk=pk)
    except Country.DoesNotExist:
        return Response({"status": "error", "message": "Country not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("countries_*")
    version = cache.get("countries_cache_version", 1)
    cache.set("countries_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Country {status_text}"})

# =========================
# CUSTOMER CATEGORY VIEWS
# =========================

@api_view(['POST'])
def create_customer_category(request):
    serializer = CustomerCategoryUpsertSerializer(data=request.data)
    if serializer.is_valid():
        obj = serializer.save()
        cache.delete_pattern("customer_categories_*")
        version = cache.get("customer_categories_cache_version", 1)
        cache.set("customer_categories_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Customer Category created",
            "data": CustomerCategoryListSerializer(obj).data
        }, status=201)
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def list_customer_categories(request):
    search_query = request.query_params.get('search', '').strip()
    char_filter = request.query_params.get('starts_with', '').strip()
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    cache_key_data = f"customer_categories_{search_query}_{char_filter}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('customer_categories_cache_version', 1)
    versioned_key = f"customer_categories_{cache_version}_{cache_key}"

    cached = cache.get(versioned_key)
    if cached:
        return Response({
            "status": "ok",
            "message": "Customer Categories fetched (cached)",
            "data": cached
        })

    queryset = CustomerCategory.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(category_code__icontains=search_query) |
            Q(category_name__icontains=search_query) |
            Q(rate_category__icontains=search_query)
        )
    if char_filter:
        queryset = queryset.filter(category_code__istartswith=char_filter)

    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CustomerCategoryListSerializer(page, many=True)
    response_data = paginator.get_paginated_response(serializer.data).data

    cache.set(versioned_key, response_data, timeout=180)
    return Response({
        "status": "ok",
        "message": "Customer Categories fetched",
        "data": response_data
    })

@api_view(['PATCH'])
def update_customer_category(request, pk):
    try:
        obj = CustomerCategory.objects.get(pk=pk, is_active=True)
    except CustomerCategory.DoesNotExist:
        return Response({"status": "error", "message": "Customer Category not found"}, status=404)

    serializer = CustomerCategoryUpsertSerializer(obj, data=request.data, partial=True)
    if serializer.is_valid():
        obj = serializer.save(is_updated=True)
        cache.delete_pattern("customer_categories_*")
        version = cache.get("customer_categories_cache_version", 1)
        cache.set("customer_categories_cache_version", version + 1)
        return Response({
            "status": "ok",
            "message": "Customer Category updated",
            "data": CustomerCategoryListSerializer(obj).data
        })
    return Response({"status": "error", "message": serializer.errors}, status=400)

@api_view(['GET'])
def customer_category_detail(request, pk):
    try:
        obj = CustomerCategory.objects.get(pk=pk, is_active=True)
    except CustomerCategory.DoesNotExist:
        return Response({"status": "error", "message": "Customer Category not found"}, status=404)
    return Response({
        "status": "ok",
        "message": "Customer Category fetched",
        "data": CustomerCategoryListSerializer(obj).data
    })

@api_view(['PATCH'])
def deactivate_customer_category(request, pk):
    try:
        obj = CustomerCategory.objects.get(pk=pk)
    except CustomerCategory.DoesNotExist:
        return Response({"status": "error", "message": "Customer Category not found"}, status=404)

    obj.is_active = not obj.is_active
    obj.save(update_fields=['is_active'])
    cache.delete_pattern("customer_categories_*")
    version = cache.get("customer_categories_cache_version", 1)
    cache.set("customer_categories_cache_version", version + 1)

    status_text = "activated" if obj.is_active else "deactivated"
    return Response({"status": "ok", "message": f"Customer Category {status_text}"})