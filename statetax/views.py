from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .models import StateTaxCategoryForRate
from .serializers import StateTaxCategoryDetailSerializer,StateTaxCategoryListSerializer,StoreDetailSerializer,StoreListSerializer,SupplierDetailSerializer,SupplierListSerializer
from .models import StateTaxCategoryForRate,Store,Supplier

# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'
# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'
# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'
# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'

# Create your views here.
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_state_tax_category(request):
    """
    Create a new StateTaxCategoryForRate with optimized cache invalidation
    """
    serializer = StateTaxCategoryDetailSerializer(data=request.data)
    if serializer.is_valid():
        tax_category = serializer.save()

        # Efficient cache invalidation
        cache.delete('state_tax_categories_metadata')         # Clear metadata cache
        cache.delete_pattern('state_tax_categories_list_*')   # For Redis delete_pattern if used

        # Increment cache version for all lists
        current_version = cache.get('state_tax_categories_cache_version', 1)
        cache.set('state_tax_categories_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "State tax category created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "State tax category creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_state_tax_categories(request):
    """
    Optimized StateTaxCategoryForRate listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active records (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    state_id = request.query_params.get('state')        # optional filter
    hsn_id = request.query_params.get('hsn')            # optional filter
    tax_id = request.query_params.get('id')             # optional ID filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"state_tax_categories_active_{search_query}_{state_id}_{hsn_id}_{tax_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('state_tax_categories_cache_version', 1)
    versioned_cache_key = f"state_tax_categories_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "State tax categories retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active
    queryset = StateTaxCategoryForRate.objects.filter(is_updated=True).select_related('state', 'hsn').only(
        'id', 'state', 'hsn',
        'from_range', 'to_range', 'gst', 'igst',
        'created_by', 'created_date', 'modified_by', 'modified_date', 'is_updated'
    ).order_by('created_date')

    # Optional filters
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if hsn_id:
        queryset = queryset.filter(hsn_id=hsn_id)
    if tax_id:
        queryset = queryset.filter(id=tax_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(state__state_name__icontains=search_query) |
            Q(hsn__code__icontains=search_query) |
            Q(hsn__short_description__icontains=search_query) |
            Q(from_range__icontains=search_query) |
            Q(to_range__icontains=search_query) |
            Q(gst__icontains=search_query) |
            Q(igst__icontains=search_query) |
            Q(created_by__icontains=search_query) |
            Q(modified_by__icontains=search_query)
        )
        # Numeric search for ID / FK
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(hsn_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = StateTaxCategoryListSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data
    cache_data = {
        'pagination': {
            'count': response_data['count'],
            'total_pages': response_data['total_pages'],
            'current_page': response_data['current_page'],
            'page_size': response_data['page_size'],
            'next': response_data['next'],
            'previous': response_data['previous']
        },
        'results': response_data['results']
    }

    # Cache the response
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "State tax categories retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_state_tax_category(request, pk):
    """
    Update an existing StateTaxCategoryForRate with optimized cache invalidation
    """
    try:
        tax_category = StateTaxCategoryForRate.objects.get(pk=pk)
    except StateTaxCategoryForRate.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State tax category not found"
        }, status=404)

    # Partial update if PATCH
    partial = request.method == "PATCH"
    serializer = StateTaxCategoryDetailSerializer(tax_category, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('state_tax_categories_metadata')
        cache.delete_pattern('state_tax_categories_list_*')

        # Increment cache version (useful for Redis caching)
        current_version = cache.get('state_tax_categories_cache_version', 1)
        cache.set('state_tax_categories_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "State tax category updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "State tax category update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_state_tax_category(request, pk):
    """
    Soft delete (deactivate) a StateTaxCategoryForRate by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        state_tax_category = StateTaxCategoryForRate.objects.get(pk=pk)
    except StateTaxCategoryForRate.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State Tax Category not found"
        }, status=404)

    if not state_tax_category.is_updated:
        return Response({
            "status": "error",
            "message": "State Tax Category is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    state_tax_category.is_updated = False
    state_tax_category.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('state_tax_categories_metadata')
    cache.delete_pattern('state_tax_categories_list_*')

    # Increment cache version
    current_version = cache.get('state_tax_categories_cache_version', 1)
    cache.set('state_tax_categories_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "State Tax Category deactivated successfully",
        "data": {
            "id": state_tax_category.id,
            "state": state_tax_category.state.id,
            "hsn": state_tax_category.hsn.id,
            "from_range": state_tax_category.from_range,
            "to_range": state_tax_category.to_range,
            "gst": state_tax_category.gst,
            "igst": state_tax_category.igst,
            "is_updated": state_tax_category.is_updated
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def state_tax_category_detail(request, pk):
    """
    Retrieve the details of a single StateTaxCategoryForRate by ID
    Only returns active records (is_updated=True)
    """
    try:
        state_tax_category = StateTaxCategoryForRate.objects.select_related('state', 'hsn').get(pk=pk, is_updated=True)
    except StateTaxCategoryForRate.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State Tax Category not found or inactive"
        }, status=404)

    serializer = StateTaxCategoryListSerializer(state_tax_category)

    return Response({
        "status": "ok",
        "message": "State Tax Category details retrieved successfully",
        "data": serializer.data
    }, status=200)

@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_store(request):
    """
    Create a new Store with optimized cache invalidation
    """
    serializer = StoreDetailSerializer(data=request.data)
    if serializer.is_valid():
        store = serializer.save()

        # Efficient cache invalidation
        cache.delete('stores_metadata')           # Clear metadata cache
        cache.delete_pattern('stores_list_*')     # For Redis delete_pattern if used

        # Increment cache version for all store lists
        current_version = cache.get('stores_cache_version', 1)
        cache.set('stores_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Store created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Store creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_stores(request):
    """
    Optimized Store listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active stores (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')           # optional filter
    state_id = request.query_params.get('state')         # optional filter
    transport_id = request.query_params.get('transport') # optional filter
    currency_id = request.query_params.get('currency')   # optional filter
    store_id = request.query_params.get('id')            # optional ID-based filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"stores_active_{search_query}_{city_id}_{state_id}_{transport_id}_{currency_id}_{store_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('stores_cache_version', 1)
    versioned_cache_key = f"stores_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Stores retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active stores
    queryset = Store.objects.filter(is_updated=True).select_related(
        'city', 'state', 'currency', 'transport'
    ).only(
        'id', 'store_code', 'store_name', 'dealer_type', 'gst_number',
        'address1', 'address2', 'address3', 'city', 'state',
        'pincode', 'phone', 'fax', 'abbreviation',
        'dl_number', 'cst_number', 'tin_number', 'is_warehouse',
        'warehouse_code', 'rate_category', 'dshopaid_license_number',
        'rate_type', 'transferout_export', 'transport', 'distance_km',
        'store_cluster', 'currency', 'alternate_store_code',
        'tan_number', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if transport_id:
        queryset = queryset.filter(transport_id=transport_id)
    if currency_id:
        queryset = queryset.filter(currency_id=currency_id)
    if store_id:
        queryset = queryset.filter(id=store_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(store_code__icontains=search_query) |
            Q(store_name__icontains=search_query) |
            Q(gst_number__icontains=search_query) |
            Q(dealer_type__icontains=search_query) |
            Q(rate_category__icontains=search_query) |
            Q(rate_type__icontains=search_query) |
            Q(city__city_code__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(currency__currency_code__icontains=search_query) |
            Q(transport__contact_person__icontains=search_query)
        )
        # Include numeric search for ID and foreign keys
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(transport_id=int(search_query)) |
                Q(currency_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = StoreListSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data
    cache_data = {
        'pagination': {
            'count': response_data['count'],
            'total_pages': response_data['total_pages'],
            'current_page': response_data['current_page'],
            'page_size': response_data['page_size'],
            'next': response_data['next'],
            'previous': response_data['previous']
        },
        'results': response_data['results']
    }

    # Cache the response for performance
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Stores retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_store(request, pk):
    """
    Update an existing Store with optimized cache invalidation
    """
    try:
        store = Store.objects.get(pk=pk)
    except Store.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Store not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = StoreDetailSerializer(store, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('stores_metadata')
        cache.delete_pattern('stores_list_*')

        # Increment cache version (useful for Redis caching)
        current_version = cache.get('stores_cache_version', 1)
        cache.set('stores_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Store updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Store update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_store(request, pk):
    """
    Soft delete (deactivate) a Store by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        store = Store.objects.get(pk=pk)
    except Store.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Store not found"
        }, status=404)

    if not store.is_updated:
        return Response({
            "status": "error",
            "message": "Store is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    store.is_updated = False
    store.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('stores_metadata')
    cache.delete_pattern('stores_list_*')

    # Increment cache version
    current_version = cache.get('stores_cache_version', 1)
    cache.set('stores_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Store deactivated successfully",
        "data": {
            "id": store.id,
            "store_code": store.store_code,
            "store_name": store.store_name,
            "is_updated": store.is_updated,
            "city": store.city.id if store.city else None,
            "state": store.state.id if store.state else None,
            "transport": store.transport.id if store.transport else None,
            "currency": store.currency.id if store.currency else None
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def store_detail(request, pk):
    """
    Retrieve the details of a single Store by ID
    Only returns active records (is_updated=True)
    """
    try:
        store = Store.objects.select_related('city', 'state', 'currency', 'transport').get(pk=pk, is_updated=True)
    except Store.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Store not found or inactive"
        }, status=404)

    serializer = StoreListSerializer(store)

    return Response({
        "status": "ok",
        "message": "Store details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_supplier(request):
    """
    Create a new Supplier with optimized cache invalidation.
    """
    serializer = SupplierDetailSerializer(data=request.data)
    if serializer.is_valid():
        supplier = serializer.save()

        # Efficient cache invalidation for supplier data
        cache.delete('suppliers_metadata')          # Clear metadata cache
        cache.delete_pattern('suppliers_list_*')    # Remove paginated lists if using Redis backend

        # Increment cache version to force refresh on cached supplier lists
        current_version = cache.get('suppliers_cache_version', 1)
        cache.set('suppliers_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Supplier created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Supplier creation failed",
        "errors": serializer.errors
    }, status=400)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_suppliers(request):
    """
    Optimized Supplier listing with filtering, search, pagination, and caching.
    Only returns active suppliers (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    state_id = request.query_params.get('state')
    area_id = request.query_params.get('area')
    transport_id = request.query_params.get('transport')
    currency_id = request.query_params.get('currency')
    supplier_id = request.query_params.get('id')
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"suppliers_active_{search_query}_{state_id}_{area_id}_{transport_id}_{currency_id}_{supplier_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('suppliers_cache_version', 1)
    versioned_cache_key = f"suppliers_{cache_version}_{cache_key}"

    # Return cached data if available
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Suppliers retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active suppliers
    queryset = Supplier.objects.filter(is_updated=True).select_related(
        'state', 'area', 'transport', 'currency', 'supplier_category'
    ).only(
        'id', 'supplier_code', 'supplier_name', 'dealer_type', 'gst_number',
        'aadhar_number', 'address1', 'address2', 'address3',
        'transport', 'state', 'pincode', 'telephone', 'mobile_no',
        'email', 'pan_number', 'tan_number', 'cst_number', 'dl_number',
        'supplier_type', 'tin', 'vat_dealer_type', 'payment_mode', 'account_type',
        'product_type', 'compute_product_disc', 'compute_overall_disc',
        'calculate_tax_for_free', 'area', 'return_mode', 'less', 'return_adjustment',
        'expiry_damage_less', 'contact_person1', 'supplier_category',
        'contact_person2', 'contact_person1_phone', 'contact_person2_phone',
        'item_cost_with_other_cost', 'allow_sms', 'payment_at', 'po_approval_required',
        'currency', 'sales_rep_mobile_no', 'distance_km', 'web_order_enabled',
        'due_date_as_cheque_date', 'enable_for_tcs', 'enable_for_tds',
        'inhouse_expiry_consider_free_as_salable', 'dl_number1',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Apply filters
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if area_id:
        queryset = queryset.filter(area_id=area_id)
    if transport_id:
        queryset = queryset.filter(transport_id=transport_id)
    if currency_id:
        queryset = queryset.filter(currency_id=currency_id)
    if supplier_id:
        queryset = queryset.filter(id=supplier_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(supplier_code__icontains=search_query) |
            Q(supplier_name__icontains=search_query) |
            Q(gst_number__icontains=search_query) |
            Q(dealer_type__icontains=search_query) |
            Q(payment_mode__icontains=search_query) |
            Q(account_type__icontains=search_query) |
            Q(product_type__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(area__name__icontains=search_query) |
            Q(transport__transport_type__icontains=search_query) |
            Q(currency__currency_code__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(area_id=int(search_query)) |
                Q(transport_id=int(search_query)) |
                Q(currency_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = SupplierListSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data
    cache_data = {
        'pagination': {
            'count': response_data['count'],
            'total_pages': response_data['total_pages'],
            'current_page': response_data['current_page'],
            'page_size': response_data['page_size'],
            'next': response_data['next'],
            'previous': response_data['previous']
        },
        'results': response_data['results']
    }

    # Cache for performance
    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Suppliers retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_supplier(request, pk):
    """
    Update an existing Supplier with optimized cache invalidation
    """
    try:
        supplier = Supplier.objects.get(pk=pk)
    except Supplier.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = SupplierDetailSerializer(supplier, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('suppliers_metadata')
        cache.delete_pattern('suppliers_list_*')

        # Increment cache version (useful for Redis or multi-node caching)
        current_version = cache.get('suppliers_cache_version', 1)
        cache.set('suppliers_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Supplier updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Supplier update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_supplier(request, pk):
    """
    Soft delete (deactivate) a Supplier by setting is_updated=False.
    Optimized with cache invalidation and structured response.
    """
    try:
        supplier = Supplier.objects.get(pk=pk)
    except Supplier.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier not found"
        }, status=404)

    if not supplier.is_updated:
        return Response({
            "status": "error",
            "message": "Supplier is already deactivated"
        }, status=400)

    # ✅ Soft delete (deactivate)
    supplier.is_updated = False
    supplier.save(update_fields=["is_updated"])

    # ✅ Cache invalidation — keep naming consistent across modules
    cache.delete('suppliers_metadata')
    cache.delete_pattern('suppliers_list_*')

    # ✅ Increment cache version for automatic refresh in cached views
    current_version = cache.get('suppliers_cache_version', 1)
    cache.set('suppliers_cache_version', current_version + 1, timeout=None)

    # ✅ Construct response
    return Response({
        "status": "ok",
        "message": "Supplier deactivated successfully",
        "data": {
            "id": supplier.id,
            "supplier_code": supplier.supplier_code,
            "supplier_name": supplier.supplier_name,
            "is_updated": supplier.is_updated,
            "state": supplier.state.id if supplier.state else None,
            "area": supplier.area.id if supplier.area else None,
            "transport": supplier.transport.id if supplier.transport else None,
            "currency": supplier.currency.id if supplier.currency else None
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def supplier_detail(request, pk):
    """
    Retrieve the details of a single Supplier by ID.
    Only returns active records (is_updated=True).
    Optimized with select_related for related fields.
    """
    try:
        supplier = (
            Supplier.objects
            .select_related('state', 'area', 'transport', 'currency', 'supplier_category')
            .get(pk=pk, is_updated=True)
        )
    except Supplier.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Supplier not found or inactive"
        }, status=404)

    serializer = SupplierListSerializer(supplier)

    return Response({
        "status": "ok",
        "message": "Supplier details retrieved successfully",
        "data": serializer.data
    }, status=200)


