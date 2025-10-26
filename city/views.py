from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .models import State,City,Area
from .serializers import StateDetailSerializer,StateListSerializer,CityDetailSerializer,CityListSerializer,AreaDetailSerializer,AreaListSerializer
# Reuse your throttles
# class UpdateRateThrottle(UserRateThrottle):
#     scope = 'update'

# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'
# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'

# class DeleteRateThrottle(UserRateThrottle):
#     scope = 'delete'

# add state
@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_state(request):
    """
    Create a new State with optimized cache invalidation
    """
    serializer = StateDetailSerializer(data=request.data)
    if serializer.is_valid():
        state = serializer.save()

        # Efficient cache invalidation
        cache.delete('states_metadata')            # Clear metadata cache
        cache.delete_pattern('states_list_*')      # If using Redis with delete_pattern

        # Alternative: increment cache version for all state lists
        current_version = cache.get('states_cache_version', 1)
        cache.set('states_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "State created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        "status": "error",
        "message": "State creation failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_states(request):
    """
    Optimized state listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active states only (is_updated=True)
    - By `id`
    - By `country`
    - By `search`
    """
    search_query = request.query_params.get('search', '').strip()
    country_id = request.query_params.get('country')  # optional filter by country
    state_id = request.query_params.get('id')        # optional filter by state id
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"states_active_{search_query}_{country_id}_{state_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('states_cache_version', 1)
    versioned_cache_key = f"states_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "States retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active states
    queryset = State.objects.filter(is_updated=True).select_related('country').only(
        'id', 'state_code', 'state_name', 'abbreviation', 'gst_code',
        'state_type', 'is_updated', 'created_at', 'country__country_name'
    ).order_by('created_at')

    # Optional filter by state_id
    if state_id and state_id.isdigit():
        queryset = queryset.filter(id=int(state_id))

    # Optional filter by country_id
    if country_id and country_id.isdigit():
        queryset = queryset.filter(country_id=int(country_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(state_name__icontains=search_query) |
            Q(state_code__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(country__country_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(country_id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = StateListSerializer(page, many=True)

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
        "message": "States retrieved successfully",
        "data": cache_data
    }, status=200)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_state(request, pk):
    """
    Update an existing state with optimized cache invalidation
    """
    try:
        state = State.objects.get(pk=pk)
    except State.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = StateDetailSerializer(state, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('states_metadata')
        cache.delete_pattern('states_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('states_cache_version', 1)
        cache.set('states_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "State updated successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    return Response({
        "status": "error",
        "message": "State update failed",
        "errors": serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_state(request, pk):
    """
    Soft delete (deactivate) a state by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        state = State.objects.get(pk=pk)
    except State.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State not found"
        }, status=404)

    if not state.is_updated:
        return Response({
            "status": "error",
            "message": "State is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    state.is_updated = False
    state.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('states_metadata')
    cache.delete_pattern('states_list_*')

    # Increment cache version
    current_version = cache.get('states_cache_version', 1)
    cache.set('states_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "State deactivated successfully",
        "data": {
            "id": state.id,
            "state_code": state.state_code,
            "state_name": state.state_name,
            "is_updated": state.is_updated,
            "country": state.country.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def state_detail(request, pk):
    """
    Retrieve the details of a single state by ID
    """
    try:
        state = State.objects.select_related('country').get(pk=pk, is_updated=True)
    except State.DoesNotExist:
        return Response({
            "status": "error",
            "message": "State not found or inactive"
        }, status=404)

    serializer = StateDetailSerializer(state)

    return Response({
        "status": "ok",
        "message": "State details retrieved successfully",
        "data": serializer.data
    }, status=200)



@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_city(request):
    """
    Create a new City with optimized cache invalidation
    """
    serializer = CityDetailSerializer(data=request.data)
    if serializer.is_valid():
        city = serializer.save()

        # Efficient cache invalidation
        cache.delete('cities_metadata')           # Clear metadata cache
        cache.delete_pattern('cities_list_*')     # If using Redis with delete_pattern

        # Increment cache version for all city lists
        current_version = cache.get('cities_cache_version', 1)
        cache.set('cities_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "City created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "City creation failed",
        "errors": serializer.errors
    }, status=400)



@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_cities(request):
    """
    Optimized city listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active cities only (is_updated=True)
    - By `id`
    - By `state`
    - By `search`
    """
    search_query = request.query_params.get('search', '').strip()
    state_id = request.query_params.get('state')   # optional filter by state
    city_id = request.query_params.get('id')       # optional filter by city id
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"cities_active_{search_query}_{state_id}_{city_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('cities_cache_version', 1)
    versioned_cache_key = f"cities_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Cities retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active cities
    queryset = City.objects.filter(is_updated=True).select_related('state', 'state__country').only(
        'id', 'city_code', 'city_name', 'abbreviation',
        'state', 'state__state_name', 'state__country__country_name',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filter by city_id
    if city_id and city_id.isdigit():
        queryset = queryset.filter(id=int(city_id))

    # Optional filter by state_id
    if state_id and state_id.isdigit():
        queryset = queryset.filter(state_id=int(state_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(city_name__icontains=search_query) |
            Q(city_code__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(state__country__country_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(state_id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CityListSerializer(page, many=True)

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
        "message": "Cities retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_city(request, pk):
    """
    Update an existing city with optimized cache invalidation
    """
    try:
        city = City.objects.get(pk=pk)
    except City.DoesNotExist:
        return Response({
            "status": "error",
            "message": "City not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = CityDetailSerializer(city, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('cities_metadata')
        cache.delete_pattern('cities_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('cities_cache_version', 1)
        cache.set('cities_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "City updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "City update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_city(request, pk):
    """
    Soft delete (deactivate) a city by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        city = City.objects.get(pk=pk)
    except City.DoesNotExist:
        return Response({
            "status": "error",
            "message": "City not found"
        }, status=404)

    if not city.is_updated:
        return Response({
            "status": "error",
            "message": "City is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    city.is_updated = False
    city.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('cities_metadata')
    cache.delete_pattern('cities_list_*')

    # Increment cache version
    current_version = cache.get('cities_cache_version', 1)
    cache.set('cities_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "City deactivated successfully",
        "data": {
            "id": city.id,
            "city_code": city.city_code,
            "city_name": city.city_name,
            "is_updated": city.is_updated,
            "state": city.state.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def city_detail(request, pk):
    """
    Retrieve the details of a single city by ID
    """
    try:
        city = City.objects.select_related('state', 'state__country').get(pk=pk, is_updated=True)
    except City.DoesNotExist:
        return Response({
            "status": "error",
            "message": "City not found or inactive"
        }, status=404)

    serializer = CityDetailSerializer(city)

    return Response({
        "status": "ok",
        "message": "City details retrieved successfully",
        "data": serializer.data
    }, status=200)



@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_area(request):
    """
    Create a new Area with optimized cache invalidation
    """
    serializer = AreaDetailSerializer(data=request.data)
    if serializer.is_valid():
        area = serializer.save()

        # Efficient cache invalidation
        cache.delete('areas_metadata')            # Clear metadata cache
        cache.delete_pattern('areas_list_*')      # If using Redis with delete_pattern

        # Increment cache version for all area lists
        current_version = cache.get('areas_cache_version', 1)
        cache.set('areas_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Area created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Area creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_areas(request):
    """
    Optimized area listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active areas only (is_updated=True)
    - By `id`
    - By `city`
    - By `state`
    - By `search`
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')     # optional filter by city
    state_id = request.query_params.get('state')   # optional filter by state
    area_id = request.query_params.get('id')       # optional filter by area id
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"areas_active_{search_query}_{city_id}_{state_id}_{area_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('areas_cache_version', 1)
    versioned_cache_key = f"areas_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Areas retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active areas
    queryset = Area.objects.filter(is_updated=True).select_related(
        'city', 'state', 'state__country'
    ).only(
        'id', 'area_code', 'description', 'abbreviation',
        'city', 'city__city_name',
        'state', 'state__state_name',
        'state__country__country_name',
        'last_bill_ack_no', 'last_bill_ack_page_no',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filter by area_id
    if area_id and area_id.isdigit():
        queryset = queryset.filter(id=int(area_id))

    # Optional filter by city_id
    if city_id and city_id.isdigit():
        queryset = queryset.filter(city_id=int(city_id))

    # Optional filter by state_id
    if state_id and state_id.isdigit():
        queryset = queryset.filter(state_id=int(state_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(area_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(state__country__country_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query))
            )

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = AreaListSerializer(page, many=True)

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
        "message": "Areas retrieved successfully",
        "data": cache_data
    }, status=200)

@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_area(request, pk):
    """
    Update an existing area with optimized cache invalidation
    """
    try:
        area = Area.objects.get(pk=pk)
    except Area.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Area not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = AreaDetailSerializer(area, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('areas_metadata')
        cache.delete_pattern('areas_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('areas_cache_version', 1)
        cache.set('areas_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Area updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Area update failed",
        "errors": serializer.errors
    }, status=400)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_area(request, pk):
    """
    Soft delete (deactivate) an area by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        area = Area.objects.get(pk=pk)
    except Area.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Area not found"
        }, status=404)

    if not area.is_updated:
        return Response({
            "status": "error",
            "message": "Area is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    area.is_updated = False
    area.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('areas_metadata')
    cache.delete_pattern('areas_list_*')

    # Increment cache version
    current_version = cache.get('areas_cache_version', 1)
    cache.set('areas_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Area deactivated successfully",
        "data": {
            "id": area.id,
            "area_code": area.area_code,
            "description": area.description,
            "is_updated": area.is_updated,
            "city": area.city.id,
            "state": area.state.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def area_detail(request, pk):
    """
    Retrieve the details of a single area by ID
    """
    try:
        area = Area.objects.select_related('city', 'state', 'state__country').get(pk=pk, is_updated=True)
    except Area.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Area not found or inactive"
        }, status=404)

    serializer = AreaListSerializer(area)

    return Response({
        "status": "ok",
        "message": "Area details retrieved successfully",
        "data": serializer.data
    }, status=200)




