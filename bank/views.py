from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .serializers import CustomerBankDetailSerializer,CustomerBankListSerializer,UserBankDetailSerializer,UserBankListSerializer
from .models import CustomerBank,UserBank

# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'

# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'
# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'

# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_customer_bank(request):
    """
    Create a new CustomerBank with optimized cache invalidation
    """
    serializer = CustomerBankDetailSerializer(data=request.data)
    if serializer.is_valid():
        customer_bank = serializer.save()

        # Efficient cache invalidation
        cache.delete('customer_banks_metadata')
        cache.delete_pattern('customer_banks_list_*')

        # Increment cache version for all customer bank lists
        current_version = cache.get('customer_banks_cache_version', 1)
        cache.set('customer_banks_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "CustomerBank created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "CustomerBank creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_customer_banks(request):
    """
    Optimized CustomerBank listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active banks only (is_updated=True)
    - By `id`
    - By `supplier`, `city`, `state`
    - Search
    """
    search_query = request.query_params.get('search', '').strip()
    supplier_id = request.query_params.get('supplier')
    city_id = request.query_params.get('city')
    state_id = request.query_params.get('state')
    bank_id = request.query_params.get('id')
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"customer_banks_active_{search_query}_{supplier_id}_{city_id}_{state_id}_{bank_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('customer_banks_cache_version', 1)
    versioned_cache_key = f"customer_banks_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "CustomerBanks retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active banks
    queryset = CustomerBank.objects.filter(is_updated=True).select_related(
        'supplier', 'city', 'state'
    ).only(
        'id', 'supplier', 'supplier__supplier_name',
        'bank_code', 'bank_name', 'abbreviation',
        'telephone', 'email', 'address1', 'address2', 'address3',
        'city', 'city__city_name',
        'state', 'state__state_name',
        'pincode', 'ifsc_code', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if bank_id and bank_id.isdigit():
        queryset = queryset.filter(id=int(bank_id))
    if supplier_id and supplier_id.isdigit():
        queryset = queryset.filter(supplier_id=int(supplier_id))
    if city_id and city_id.isdigit():
        queryset = queryset.filter(city_id=int(city_id))
    if state_id and state_id.isdigit():
        queryset = queryset.filter(state_id=int(state_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(bank_code__icontains=search_query) |
            Q(bank_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(telephone__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(supplier__supplier_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(supplier_id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CustomerBankListSerializer(page, many=True)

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
        "message": "CustomerBanks retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_customer_bank(request, pk):
    """
    Update an existing CustomerBank with optimized cache invalidation
    """
    try:
        customer_bank = CustomerBank.objects.get(pk=pk)
    except CustomerBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "CustomerBank not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = CustomerBankDetailSerializer(customer_bank, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('customer_banks_metadata')
        cache.delete_pattern('customer_banks_list_*')

        # Increment cache version
        current_version = cache.get('customer_banks_cache_version', 1)
        cache.set('customer_banks_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "CustomerBank updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "CustomerBank update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_customer_bank(request, pk):
    """
    Soft delete (deactivate) a CustomerBank by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        customer_bank = CustomerBank.objects.get(pk=pk)
    except CustomerBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "CustomerBank not found"
        }, status=404)

    if not customer_bank.is_updated:
        return Response({
            "status": "error",
            "message": "CustomerBank is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    customer_bank.is_updated = False
    customer_bank.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('customer_banks_metadata')
    cache.delete_pattern('customer_banks_list_*')

    # Increment cache version
    current_version = cache.get('customer_banks_cache_version', 1)
    cache.set('customer_banks_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "CustomerBank deactivated successfully",
        "data": {
            "id": customer_bank.id,
            "supplier": customer_bank.supplier.id,
            "bank_code": customer_bank.bank_code,
            "bank_name": customer_bank.bank_name,
            "city": customer_bank.city.id,
            "state": customer_bank.state.id,
            "is_updated": customer_bank.is_updated
        }
    }, status=200)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def customer_bank_detail(request, pk):
    """
    Retrieve the details of a single CustomerBank by ID
    Only returns active CustomerBanks (is_updated=True)
    """
    try:
        customer_bank = CustomerBank.objects.select_related(
            'supplier', 'city', 'state'
        ).get(pk=pk, is_updated=True)
    except CustomerBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "CustomerBank not found or inactive"
        }, status=404)

    serializer = CustomerBankDetailSerializer(customer_bank)

    return Response({
        "status": "ok",
        "message": "CustomerBank details retrieved successfully",
        "data": serializer.data
    }, status=200)



@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_user_bank(request):
    """
    Create a new UserBank with optimized cache invalidation
    """
    serializer = UserBankDetailSerializer(data=request.data)
    if serializer.is_valid():
        user_bank = serializer.save()

        # Efficient cache invalidation
        cache.delete('user_banks_metadata')
        cache.delete_pattern('user_banks_list_*')  # if using Redis

        # Increment cache version for all user bank lists
        current_version = cache.get('user_banks_cache_version', 1)
        cache.set('user_banks_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "UserBank created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "UserBank creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_user_banks(request):
    """
    Optimized UserBank listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active banks only (is_updated=True)
    - By `id`
    - By `user`, `city`, `state`
    - Search
    """
    search_query = request.query_params.get('search', '').strip()
    user_id = request.query_params.get('user')
    city_id = request.query_params.get('city')
    state_id = request.query_params.get('state')
    bank_id = request.query_params.get('id')
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"user_banks_active_{search_query}_{user_id}_{city_id}_{state_id}_{bank_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('user_banks_cache_version', 1)
    versioned_cache_key = f"user_banks_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "UserBanks retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active banks
    queryset = UserBank.objects.filter(is_updated=True).select_related(
        'user', 'city', 'state'
    ).only(
        'id', 'user', 'user__username',
        'bank_code', 'bank_name', 'abbreviation',
        'telephone', 'email', 'account_no',
        'address1', 'address2', 'address3',
        'city', 'city__city_name',
        'state', 'state__state_name',
        'pincode', 'old_code', 'cheque_template',
        'eligible_for_cash_pickup', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if bank_id and bank_id.isdigit():
        queryset = queryset.filter(id=int(bank_id))
    if user_id and user_id.isdigit():
        queryset = queryset.filter(user_id=int(user_id))
    if city_id and city_id.isdigit():
        queryset = queryset.filter(city_id=int(city_id))
    if state_id and state_id.isdigit():
        queryset = queryset.filter(state_id=int(state_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(bank_code__icontains=search_query) |
            Q(bank_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(telephone__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(account_no__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(user__username__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(user_id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = UserBankListSerializer(page, many=True)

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
        "message": "UserBanks retrieved successfully",
        "data": cache_data
    }, status=200)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_user_bank(request, pk):
    """
    Update an existing UserBank with optimized cache invalidation
    """
    try:
        user_bank = UserBank.objects.get(pk=pk)
    except UserBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "UserBank not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = UserBankDetailSerializer(user_bank, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('user_banks_metadata')
        cache.delete_pattern('user_banks_list_*')

        # Increment cache version for cache versioning
        current_version = cache.get('user_banks_cache_version', 1)
        cache.set('user_banks_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "UserBank updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "UserBank update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_user_bank(request, pk):
    """
    Soft delete (deactivate) a UserBank by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        user_bank = UserBank.objects.get(pk=pk)
    except UserBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "UserBank not found"
        }, status=404)

    if not user_bank.is_updated:
        return Response({
            "status": "error",
            "message": "UserBank is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    user_bank.is_updated = False
    user_bank.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('user_banks_metadata')
    cache.delete_pattern('user_banks_list_*')

    # Increment cache version
    current_version = cache.get('user_banks_cache_version', 1)
    cache.set('user_banks_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "UserBank deactivated successfully",
        "data": {
            "id": user_bank.id,
            "user": user_bank.user.id,
            "bank_code": user_bank.bank_code,
            "bank_name": user_bank.bank_name,
            "city": user_bank.city.id,
            "state": user_bank.state.id,
            "is_updated": user_bank.is_updated
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def user_bank_detail(request, pk):
    """
    Retrieve the details of a single UserBank by ID
    Only returns active UserBanks (is_updated=True)
    """
    try:
        user_bank = UserBank.objects.select_related(
            'user', 'city', 'state'
        ).get(pk=pk, is_updated=True)
    except UserBank.DoesNotExist:
        return Response({
            "status": "error",
            "message": "UserBank not found or inactive"
        }, status=404)

    serializer = UserBankDetailSerializer(user_bank)

    return Response({
        "status": "ok",
        "message": "UserBank details retrieved successfully",
        "data": serializer.data
    }, status=200)