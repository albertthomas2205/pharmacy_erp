from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .serializers import CompanyDetailSerializer,CompanyListSerializer,TransportDetailSerializer,TransportListSerializer,ManufacturerDetailSerializer,ManufacturerListSerializer
from .models import Company,Transport,Manufacturer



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
def create_company(request):
    """
    Create a new Company with optimized cache invalidation
    """
    serializer = CompanyDetailSerializer(data=request.data)
    if serializer.is_valid():
        company = serializer.save()

        # Efficient cache invalidation
        cache.delete('companies_metadata')           # Clear metadata cache
        cache.delete_pattern('companies_list_*')     # If using Redis with delete_pattern

        # Increment cache version for all company lists
        current_version = cache.get('companies_cache_version', 1)
        cache.set('companies_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Company created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Company creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_companies(request):
    """
    Optimized company listing with filtering, search, pagination, and caching.
    Only returns active companies (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')     # optional filter by city
    state_id = request.query_params.get('state')   # optional filter by state
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"companies_active_{search_query}_{city_id}_{state_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('companies_cache_version', 1)
    versioned_cache_key = f"companies_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Companies retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active companies
    queryset = Company.objects.filter(is_updated=True).select_related(
        'city', 'state'
    ).only(
        'id', 'company_code', 'company_name', 'abbreviation',
        'address1', 'address2', 'address3',
        'city', 'city__city_name',
        'state', 'state__state_name',
        'pincode', 'contact_person', 'telephone',
        'email', 'company_url',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filter by city_id
    if city_id:
        queryset = queryset.filter(city_id=city_id)

    # Optional filter by state_id
    if state_id:
        queryset = queryset.filter(state_id=state_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(company_code__icontains=search_query) |
            Q(company_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(city_id=int(search_query)) | Q(state_id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CompanyListSerializer(page, many=True)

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
        "message": "Companies retrieved successfully",
        "data": cache_data
    }, status=200)




@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_company(request, pk):
    """
    Update an existing company with optimized cache invalidation
    """
    try:
        company = Company.objects.get(pk=pk)
    except Company.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Company not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = CompanyDetailSerializer(company, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('companies_metadata')
        cache.delete_pattern('companies_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('companies_cache_version', 1)
        cache.set('companies_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Company updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Company update failed",
        "errors": serializer.errors
    }, status=400)



@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_company(request, pk):
    """
    Soft delete (deactivate) a company by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        company = Company.objects.get(pk=pk)
    except Company.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Company not found"
        }, status=404)

    if not company.is_updated:
        return Response({
            "status": "error",
            "message": "Company is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    company.is_updated = False
    company.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('companies_metadata')
    cache.delete_pattern('companies_list_*')

    # Increment cache version
    current_version = cache.get('companies_cache_version', 1)
    cache.set('companies_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Company deactivated successfully",
        "data": {
            "id": company.id,
            "company_code": company.company_code,
            "company_name": company.company_name,
            "is_updated": company.is_updated,
            "city": company.city.id,
            "state": company.state.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def company_detail(request, pk):
    """
    Retrieve the details of a single company by ID
    Only returns active companies (is_updated=True)
    """
    try:
        company = Company.objects.select_related('city', 'state').get(pk=pk, is_updated=True)
    except Company.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Company not found or inactive"
        }, status=404)

    serializer = CompanyListSerializer(company)

    return Response({
        "status": "ok",
        "message": "Company details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_transport(request):
    """
    Create a new Transport record with optimized cache invalidation
    """
    serializer = TransportDetailSerializer(data=request.data)
    if serializer.is_valid():
        transport = serializer.save()

        # Efficient cache invalidation
        cache.delete('transports_metadata')          # Clear metadata cache
        cache.delete_pattern('transports_list_*')    # If using Redis with delete_pattern

        # Increment cache version for all transport lists
        current_version = cache.get('transports_cache_version', 1)
        cache.set('transports_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Transport created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Transport creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_transports(request):
    """
    Optimized transport listing with filtering, search, pagination, and caching.
    Only returns active transports (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')  # optional filter by city
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"transports_active_{search_query}_{city_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('transports_cache_version', 1)
    versioned_cache_key = f"transports_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Transports retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active transports
    queryset = Transport.objects.filter(is_updated=True).select_related(
        'city'
    ).only(
        'id', 'transporter_id', 'contact_person', 'transport_type',
        'address1', 'address2',
        'city', 'city__city_name',
        'pincode', 'phone', 'mobile',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filter by city_id
    if city_id:
        queryset = queryset.filter(city_id=city_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(transporter_id__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(transport_type__icontains=search_query) |
            Q(address1__icontains=search_query) |
            Q(address2__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(mobile__icontains=search_query)
        )
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(city_id=int(search_query))

        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = TransportListSerializer(page, many=True)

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
        "message": "Transports retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_transport(request, pk):
    """
    Update an existing transport with optimized cache invalidation
    """
    try:
        transport = Transport.objects.get(pk=pk)
    except Transport.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Transport not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = TransportDetailSerializer(transport, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('transports_metadata')
        cache.delete_pattern('transports_list_*')

        # Increment cache version
        current_version = cache.get('transports_cache_version', 1)
        cache.set('transports_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Transport updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Transport update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_transport(request, pk):
    """
    Soft delete (deactivate) a transport by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        transport = Transport.objects.get(pk=pk)
    except Transport.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Transport not found"
        }, status=404)

    if not transport.is_updated:
        return Response({
            "status": "error",
            "message": "Transport is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    transport.is_updated = False
    transport.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('transports_metadata')
    cache.delete_pattern('transports_list_*')

    # Increment cache version
    current_version = cache.get('transports_cache_version', 1)
    cache.set('transports_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Transport deactivated successfully",
        "data": {
            "id": transport.id,
            "transporter_id": transport.transporter_id,
            "contact_person": transport.contact_person,
            "is_updated": transport.is_updated,
            "city": transport.city.id
        }
    }, status=200)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def transport_detail(request, pk):
    """
    Retrieve the details of a single transport by ID
    Only returns active transports (is_updated=True)
    """
    try:
        transport = Transport.objects.select_related('city').get(pk=pk, is_updated=True)
    except Transport.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Transport not found or inactive"
        }, status=404)

    serializer = TransportListSerializer(transport)

    return Response({
        "status": "ok",
        "message": "Transport details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def transport_detail(request, pk):
    """
    Retrieve the details of a single transport by ID
    Only returns active transports (is_updated=True)
    """
    try:
        transport = Transport.objects.select_related('city').get(pk=pk, is_updated=True)
    except Transport.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Transport not found or inactive"
        }, status=404)

    serializer = TransportListSerializer(transport)

    return Response({
        "status": "ok",
        "message": "Transport details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_manufacturer(request):
    """
    Create a new Manufacturer with optimized cache invalidation
    """
    serializer = ManufacturerDetailSerializer(data=request.data)
    if serializer.is_valid():
        manufacturer = serializer.save()

        # Efficient cache invalidation
        cache.delete('manufacturers_metadata')           # Clear metadata cache
        cache.delete_pattern('manufacturers_list_*')     # If using Redis with delete_pattern

        # Increment cache version for all manufacturer lists
        current_version = cache.get('manufacturers_cache_version', 1)
        cache.set('manufacturers_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Manufacturer created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Manufacturer creation failed",
        "errors": serializer.errors
    }, status=400)



@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_manufacturers(request):
    """
    Optimized manufacturer listing with filtering, search, pagination, and caching.
    Supports filters:
    - Active manufacturers only (is_updated=True)
    - By `id`
    - By `city`
    - By `state`
    - By `search`
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')     # optional filter by city
    state_id = request.query_params.get('state')   # optional filter by state
    manufacturer_id = request.query_params.get('id')  # optional filter by manufacturer id
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"manufacturers_active_{search_query}_{city_id}_{state_id}_{manufacturer_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('manufacturers_cache_version', 1)
    versioned_cache_key = f"manufacturers_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Manufacturers retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active manufacturers
    queryset = Manufacturer.objects.filter(is_updated=True).select_related(
        'city', 'state'
    ).only(
        'id', 'mfr_code', 'mfr_name', 'abbreviation',
        'address1', 'address2', 'address3',
        'city', 'city__city_name',
        'state', 'state__state_name',
        'pincode', 'contact_person', 'contact_person1',
        'phone', 'fax', 'email', 'cst_no', 'tin_no',
        'print_format', 'st', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filter by manufacturer_id
    if manufacturer_id and manufacturer_id.isdigit():
        queryset = queryset.filter(id=int(manufacturer_id))

    # Optional filter by city_id
    if city_id and city_id.isdigit():
        queryset = queryset.filter(city_id=int(city_id))

    # Optional filter by state_id
    if state_id and state_id.isdigit():
        queryset = queryset.filter(state_id=int(state_id))

    # Search filter
    if search_query:
        query_filter = (
            Q(mfr_code__icontains=search_query) |
            Q(mfr_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(contact_person1__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query)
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
    serializer = ManufacturerListSerializer(page, many=True)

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
        "message": "Manufacturers retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_manufacturer(request, pk):
    """
    Update an existing Manufacturer with optimized cache invalidation
    """
    try:
        manufacturer = Manufacturer.objects.get(pk=pk)
    except Manufacturer.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Manufacturer not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = ManufacturerDetailSerializer(manufacturer, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('manufacturers_metadata')
        cache.delete_pattern('manufacturers_list_*')

        # Increment cache version (preferred for Redis)
        current_version = cache.get('manufacturers_cache_version', 1)
        cache.set('manufacturers_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Manufacturer updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Manufacturer update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_manufacturer(request, pk):
    """
    Soft delete (deactivate) a Manufacturer by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        manufacturer = Manufacturer.objects.get(pk=pk)
    except Manufacturer.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Manufacturer not found"
        }, status=404)

    if not manufacturer.is_updated:
        return Response({
            "status": "error",
            "message": "Manufacturer is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    manufacturer.is_updated = False
    manufacturer.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('manufacturers_metadata')
    cache.delete_pattern('manufacturers_list_*')

    # Increment cache version
    current_version = cache.get('manufacturers_cache_version', 1)
    cache.set('manufacturers_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Manufacturer deactivated successfully",
        "data": {
            "id": manufacturer.id,
            "mfr_code": manufacturer.mfr_code,
            "mfr_name": manufacturer.mfr_name,
            "is_updated": manufacturer.is_updated,
            "city": manufacturer.city.id,
            "state": manufacturer.state.id
        }
    }, status=200)



@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def manufacturer_detail(request, pk):
    """
    Retrieve the details of a single manufacturer by ID
    Only returns active manufacturers (is_updated=True)
    """
    try:
        manufacturer = Manufacturer.objects.select_related('city', 'state').get(pk=pk, is_updated=True)
    except Manufacturer.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Manufacturer not found or inactive"
        }, status=404)

    serializer = ManufacturerListSerializer(manufacturer)

    return Response({
        "status": "ok",
        "message": "Manufacturer details retrieved successfully",
        "data": serializer.data
    }, status=200)