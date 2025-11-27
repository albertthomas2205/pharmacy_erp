from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .serializers import DivisionDetailSerializer,DivisionListSerializer
from .models import Division

# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'
# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'
# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'
# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_division(request):
    """
    Create a new Division with optimized cache invalidation
    """
    serializer = DivisionDetailSerializer(data=request.data)
    if serializer.is_valid():
        division = serializer.save()

        # Efficient cache invalidation
        cache.delete('divisions_metadata')             # Clear metadata cache
        cache.delete_pattern('divisions_list_*')       # If using Redis with delete_pattern

        # Increment cache version for all division lists
        current_version = cache.get('divisions_cache_version', 1)
        cache.set('divisions_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Division created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Division creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_divisions(request):
    """
    Optimized Division listing with filtering, search, pagination, and caching.
    Only returns active divisions (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')
    state_id = request.query_params.get('state')
    salesrep_id = request.query_params.get('salesrep')
    division_id = request.query_params.get('id')
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"divisions_active_{search_query}_{city_id}_{state_id}_{salesrep_id}_{division_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('divisions_cache_version', 1)
    versioned_cache_key = f"divisions_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Divisions retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active divisions
    queryset = Division.objects.filter(is_updated=True).select_related(
        'city', 'state', 'cp_city', 'cp_state', 'cp_designation', 'division_sales_rep'
    ).only(
        'id', 'division_code', 'division_name', 'abbreviation',
        'mfr_code', 'telephone', 'fax', 'email',
        'address1', 'address2', 'address3',
        'city', 'city__city_name', 'state', 'state__state_name',
        'pincode', 'contact_person', 'cp_designation', 'cp_designation__designation_name',
        'cp_city', 'cp_city__city_name', 'cp_state', 'cp_state__state_name',
        'division_sales_rep', 'division_sales_rep__salesman_name',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if salesrep_id:
        queryset = queryset.filter(division_sales_rep_id=salesrep_id)
    if division_id:
        queryset = queryset.filter(id=division_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(division_code__icontains=search_query) |
            Q(division_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(telephone__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(division_sales_rep__salesman_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(division_sales_rep_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = DivisionListSerializer(page, many=True)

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
        "message": "Divisions retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_division(request, pk):
    """
    Update an existing Division with optimized cache invalidation
    """
    try:
        division = Division.objects.get(pk=pk)
    except Division.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Division not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = DivisionDetailSerializer(division, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('divisions_metadata')
        cache.delete_pattern('divisions_list_*')

        # Increment cache version for Redis/in-memory consistency
        current_version = cache.get('divisions_cache_version', 1)
        cache.set('divisions_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Division updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Division update failed",
        "errors": serializer.errors
    }, status=400)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_division(request, pk):
    """
    Soft delete (deactivate) a Division by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        division = Division.objects.get(pk=pk)
    except Division.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Division not found"
        }, status=404)

    if not division.is_updated:
        return Response({
            "status": "error",
            "message": "Division is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    division.is_updated = False
    division.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('divisions_metadata')
    cache.delete_pattern('divisions_list_*')

    # Increment cache version (for Redis/in-memory cache sync)
    current_version = cache.get('divisions_cache_version', 1)
    cache.set('divisions_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Division deactivated successfully",
        "data": {
            "id": division.id,
            "division_code": division.division_code,
            "division_name": division.division_name,
            "is_updated": division.is_updated,
            "city": division.city.id if division.city else None,
            "state": division.state.id if division.state else None,
            "division_sales_rep": division.division_sales_rep.id if division.division_sales_rep else None
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def division_detail(request, pk):
    """
    Retrieve the details of a single Division by ID
    Only returns active divisions (is_updated=True)
    """
    try:
        division = (
            Division.objects
            .select_related('city', 'state', 'division_sales_rep')
            .get(pk=pk, is_updated=True)
        )
    except Division.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Division not found or inactive"
        }, status=404)

    serializer = DivisionListSerializer(division)

    return Response({
        "status": "ok",
        "message": "Division details retrieved successfully",
        "data": serializer.data
    }, status=200)