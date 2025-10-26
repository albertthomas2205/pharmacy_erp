from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
import hashlib
from django.db.models import Q
from accounts.pagination import OptimizedLoopingAdPagination
from .serializers import EmployeeDetailSerializer,EmployeeListSerializer,SalesRepDetailSerializer,SalesRepListSerializer,DoctorDetailSerializer,DoctorListSerializer,ScheduleTypeDetailSerializer,ScheduleTypeListSerializer
from .models import Employee,SalesRep,Doctor,ScheduleType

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
def create_employee(request):
    """
    Create a new Employee with optimized cache invalidation
    """
    serializer = EmployeeDetailSerializer(data=request.data)
    if serializer.is_valid():
        employee = serializer.save()

        # Efficient cache invalidation
        cache.delete('employees_metadata')            # Clear metadata cache
        cache.delete_pattern('employees_list_*')      # If using Redis with delete_pattern

        # Increment cache version for all employee lists
        current_version = cache.get('employees_cache_version', 1)
        cache.set('employees_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Employee created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Employee creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_employees(request):
    """
    Optimized employee listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active employees (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')             # optional filter
    state_id = request.query_params.get('state')           # optional filter
    designation_id = request.query_params.get('designation')  # optional filter
    employee_id = request.query_params.get('id')           # optional ID-based filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"employees_active_{search_query}_{city_id}_{state_id}_{designation_id}_{employee_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('employees_cache_version', 1)
    versioned_cache_key = f"employees_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Employees retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active employees
    queryset = Employee.objects.filter(is_updated=True).select_related(
        'city', 'state', 'designation'
    ).only(
        'id', 'employee_code', 'employee_name', 'prefix_code',
        'designation', 'designation__designation_name',
        'address1', 'address2', 'address3',
        'city', 'city__city_name', 'state', 'state__state_name',
        'pincode', 'phone_no', 'cell_no', 'email',
        'unique_identification_number', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if designation_id:
        queryset = queryset.filter(designation_id=designation_id)
    if employee_id:
        queryset = queryset.filter(id=employee_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(employee_code__icontains=search_query) |
            Q(employee_name__icontains=search_query) |
            Q(prefix_code__icontains=search_query) |
            Q(phone_no__icontains=search_query) |
            Q(cell_no__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(designation__designation_name__icontains=search_query)
        )
        # Include numeric search for ID and foreign keys
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(designation_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = EmployeeListSerializer(page, many=True)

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
        "message": "Employees retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_employee(request, pk):
    """
    Update an existing employee with optimized cache invalidation
    """
    try:
        employee = Employee.objects.get(pk=pk)
    except Employee.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Employee not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = EmployeeDetailSerializer(employee, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('employees_metadata')
        cache.delete_pattern('employees_list_*')

        # Increment cache version (useful for Redis caching)
        current_version = cache.get('employees_cache_version', 1)
        cache.set('employees_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Employee updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Employee update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_employee(request, pk):
    """
    Soft delete (deactivate) an employee by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        employee = Employee.objects.get(pk=pk)
    except Employee.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Employee not found"
        }, status=404)

    if not employee.is_updated:
        return Response({
            "status": "error",
            "message": "Employee is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    employee.is_updated = False
    employee.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('employees_metadata')
    cache.delete_pattern('employees_list_*')

    # Increment cache version
    current_version = cache.get('employees_cache_version', 1)
    cache.set('employees_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Employee deactivated successfully",
        "data": {
            "id": employee.id,
            "employee_code": employee.employee_code,
            "employee_name": employee.employee_name,
            "is_updated": employee.is_updated,
            "city": employee.city.id,
            "state": employee.state.id,
            "designation": employee.designation.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def employee_detail(request, pk):
    """
    Retrieve the details of a single employee by ID
    Only returns active employees (is_updated=True)
    """
    try:
        employee = Employee.objects.select_related('city', 'state', 'designation').get(pk=pk, is_updated=True)
    except Employee.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Employee not found or inactive"
        }, status=404)

    serializer = EmployeeListSerializer(employee)

    return Response({
        "status": "ok",
        "message": "Employee details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_salesrep(request):
    """
    Create a new Sales Representative with optimized cache invalidation
    """
    serializer = SalesRepDetailSerializer(data=request.data)
    if serializer.is_valid():
        salesrep = serializer.save()

        # Efficient cache invalidation
        cache.delete('salesreps_metadata')           
        cache.delete_pattern('salesreps_list_*')     

        # Increment cache version for all salesrep lists
        current_version = cache.get('salesreps_cache_version', 1)
        cache.set('salesreps_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "SalesRep created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "SalesRep creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_salesreps(request):
    """
    Optimized SalesRep listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active sales reps (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')            # optional filter
    state_id = request.query_params.get('state')          # optional filter
    store_cluster_id = request.query_params.get('store_cluster')  # optional filter
    salesrep_id = request.query_params.get('id')          # optional ID filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"salesreps_active_{search_query}_{city_id}_{state_id}_{store_cluster_id}_{salesrep_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('salesreps_cache_version', 1)
    versioned_cache_key = f"salesreps_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "SalesReps retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active sales reps
    queryset = SalesRep.objects.filter(is_updated=True).select_related(
        'city', 'state', 'store_cluster'
    ).only(
        'id', 'salesman_code', 'salesman_name', 'abbreviation',
        'telephone', 'mobile_number', 'email',
        'city', 'city__city_name', 'state', 'state__state_name',
        'store_cluster', 'store_cluster__name',
        'billed_eligibility', 'billed_commission',
        'delivery_eligibility', 'salesrep_type',
        'allow_sms', 'enable_cash_pickup',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if state_id:
        queryset = queryset.filter(state_id=state_id)
    if store_cluster_id:
        queryset = queryset.filter(store_cluster_id=store_cluster_id)
    if salesrep_id:
        queryset = queryset.filter(id=salesrep_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(salesman_code__icontains=search_query) |
            Q(salesman_name__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(telephone__icontains=search_query) |
            Q(mobile_number__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__city_name__icontains=search_query) |
            Q(state__state_name__icontains=search_query) |
            Q(store_cluster__name__icontains=search_query) |
            Q(salesrep_type__icontains=search_query)
        )
        # Numeric search for IDs / FK IDs
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query)) |
                Q(state_id=int(search_query)) |
                Q(store_cluster_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = SalesRepListSerializer(page, many=True)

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
        "message": "SalesReps retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_salesrep(request, pk):
    """
    Update an existing SalesRep with optimized cache invalidation
    """
    try:
        salesrep = SalesRep.objects.get(pk=pk)
    except SalesRep.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SalesRep not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = SalesRepDetailSerializer(salesrep, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('salesreps_metadata')
        cache.delete_pattern('salesreps_list_*')

        # Increment cache version
        current_version = cache.get('salesreps_cache_version', 1)
        cache.set('salesreps_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "SalesRep updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "SalesRep update failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_salesrep(request, pk):
    """
    Soft delete (deactivate) a SalesRep by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        salesrep = SalesRep.objects.get(pk=pk)
    except SalesRep.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SalesRep not found"
        }, status=404)

    if not salesrep.is_updated:
        return Response({
            "status": "error",
            "message": "SalesRep is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    salesrep.is_updated = False
    salesrep.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('salesreps_metadata')
    cache.delete_pattern('salesreps_list_*')

    # Increment cache version
    current_version = cache.get('salesreps_cache_version', 1)
    cache.set('salesreps_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "SalesRep deactivated successfully",
        "data": {
            "id": salesrep.id,
            "salesman_code": salesrep.salesman_code,
            "salesman_name": salesrep.salesman_name,
            "is_updated": salesrep.is_updated,
            "city": salesrep.city.id,
            "state": salesrep.state.id,
            "store_cluster": salesrep.store_cluster.id if salesrep.store_cluster else None
        }
    }, status=200)

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def salesrep_detail(request, pk):
    """
    Retrieve the details of a single SalesRep by ID
    Only returns active sales reps (is_updated=True)
    """
    try:
        salesrep = SalesRep.objects.select_related('city', 'state', 'store_cluster').get(pk=pk, is_updated=True)
    except SalesRep.DoesNotExist:
        return Response({
            "status": "error",
            "message": "SalesRep not found or inactive"
        }, status=404)

    serializer = SalesRepListSerializer(salesrep)

    return Response({
        "status": "ok",
        "message": "SalesRep details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_doctor(request):
    """
    Create a new Doctor with optimized cache invalidation
    """
    serializer = DoctorDetailSerializer(data=request.data)
    if serializer.is_valid():
        doctor = serializer.save()

        # Efficient cache invalidation
        cache.delete('doctors_metadata')            # Clear metadata cache
        cache.delete_pattern('doctors_list_*')      # If using Redis with delete_pattern

        # Increment cache version for all doctor lists
        current_version = cache.get('doctors_cache_version', 1)
        cache.set('doctors_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Doctor created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Doctor creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_doctors(request):
    """
    Optimized doctor listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active doctors (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    city_id = request.query_params.get('city')            # optional filter
    doctor_id = request.query_params.get('id')            # optional ID filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"doctors_active_{search_query}_{city_id}_{doctor_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('doctors_cache_version', 1)
    versioned_cache_key = f"doctors_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Doctors retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active doctors
    queryset = Doctor.objects.filter(is_updated=True).select_related('city').only(
        'id', 'doctor_code', 'doctor_name',
        'caddress1', 'caddress2', 'caddress3',
        'cpincode', 'city', 'city__city_name',
        'clandline_number', 'cmobile_number',
        'license_no', 'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if city_id:
        queryset = queryset.filter(city_id=city_id)
    if doctor_id:
        queryset = queryset.filter(id=doctor_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(doctor_code__icontains=search_query) |
            Q(doctor_name__icontains=search_query) |
            Q(caddress1__icontains=search_query) |
            Q(caddress2__icontains=search_query) |
            Q(caddress3__icontains=search_query) |
            Q(cpincode__icontains=search_query) |
            Q(clandline_number__icontains=search_query) |
            Q(cmobile_number__icontains=search_query) |
            Q(license_no__icontains=search_query) |
            Q(city__city_name__icontains=search_query)
        )
        # Numeric search for ID / FK
        if search_query.isdigit():
            query_filter |= (
                Q(id=int(search_query)) |
                Q(city_id=int(search_query))
            )
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = DoctorListSerializer(page, many=True)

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
        "message": "Doctors retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_doctor(request, pk):
    """
    Update an existing Doctor with optimized cache invalidation
    """
    try:
        doctor = Doctor.objects.get(pk=pk)
    except Doctor.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Doctor not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = DoctorDetailSerializer(doctor, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('doctors_metadata')
        cache.delete_pattern('doctors_list_*')

        # Increment cache version
        current_version = cache.get('doctors_cache_version', 1)
        cache.set('doctors_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Doctor updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Doctor update failed",
        "errors": serializer.errors
    }, status=400)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_doctor(request, pk):
    """
    Soft delete (deactivate) a Doctor by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        doctor = Doctor.objects.get(pk=pk)
    except Doctor.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Doctor not found"
        }, status=404)

    if not doctor.is_updated:
        return Response({
            "status": "error",
            "message": "Doctor is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    doctor.is_updated = False
    doctor.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('doctors_metadata')
    cache.delete_pattern('doctors_list_*')

    # Increment cache version
    current_version = cache.get('doctors_cache_version', 1)
    cache.set('doctors_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Doctor deactivated successfully",
        "data": {
            "id": doctor.id,
            "doctor_code": doctor.doctor_code,
            "doctor_name": doctor.doctor_name,
            "is_updated": doctor.is_updated,
            "city": doctor.city.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def doctor_detail(request, pk):
    """
    Retrieve the details of a single Doctor by ID
    Only returns active doctors (is_updated=True)
    """
    try:
        doctor = Doctor.objects.select_related('city').get(pk=pk, is_updated=True)
    except Doctor.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Doctor not found or inactive"
        }, status=404)

    serializer = DoctorListSerializer(doctor)

    return Response({
        "status": "ok",
        "message": "Doctor details retrieved successfully",
        "data": serializer.data
    }, status=200)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_schedule_type(request):
    """
    Create a new ScheduleType with optimized cache invalidation
    """
    serializer = ScheduleTypeDetailSerializer(data=request.data)
    if serializer.is_valid():
        schedule_type = serializer.save()

        # Efficient cache invalidation
        cache.delete('schedule_types_metadata')           # Clear metadata cache
        cache.delete_pattern('schedule_types_list_*')     # If using Redis with delete_pattern

        # Increment cache version for all schedule type lists
        current_version = cache.get('schedule_types_cache_version', 1)
        cache.set('schedule_types_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Schedule type created successfully",
            "data": serializer.data
        }, status=201)

    return Response({
        "status": "error",
        "message": "Schedule type creation failed",
        "errors": serializer.errors
    }, status=400)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_schedule_types(request):
    """
    Optimized ScheduleType listing with filtering, search, ID-based filtering,
    pagination, and caching. Only returns active schedule types (is_updated=True).
    """
    search_query = request.query_params.get('search', '').strip()
    doctor_id = request.query_params.get('doctor')          # optional filter
    schedule_id = request.query_params.get('id')            # optional ID filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # Create unique cache key
    cache_key_data = f"schedule_types_active_{search_query}_{doctor_id}_{schedule_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('schedule_types_cache_version', 1)
    versioned_cache_key = f"schedule_types_{cache_version}_{cache_key}"

    # Return cached data if exists
    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Schedule types retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset: only active schedule types
    queryset = ScheduleType.objects.filter(is_updated=True).select_related('doctor').only(
        'id', 'schedule_code', 'description', 'abbreviation', 'color', 'prescription_alert',
        'patient_name', 'patient_address', 'patient_mobile_number',
        'doctor', 'doctor__doctor_name', 'doctor_address', 'doctor_mobile_number',
        'is_updated', 'created_at'
    ).order_by('created_at')

    # Optional filters
    if doctor_id:
        queryset = queryset.filter(doctor_id=doctor_id)
    if schedule_id:
        queryset = queryset.filter(id=schedule_id)

    # Search filter
    if search_query:
        query_filter = (
            Q(schedule_code__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(abbreviation__icontains=search_query) |
            Q(color__icontains=search_query) |
            Q(patient_name__icontains=search_query) |
            Q(patient_address__icontains=search_query) |
            Q(patient_mobile_number__icontains=search_query) |
            Q(doctor__doctor_name__icontains=search_query)
        )
        # Numeric search for ID / FK
        if search_query.isdigit():
            query_filter |= Q(id=int(search_query)) | Q(doctor_id=int(search_query))
        queryset = queryset.filter(query_filter)

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = ScheduleTypeListSerializer(page, many=True)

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
        "message": "Schedule types retrieved successfully",
        "data": cache_data
    }, status=200)


@api_view(['PUT', 'PATCH'])
# @throttle_classes([UpdateRateThrottle])
def update_schedule_type(request, pk):
    """
    Update an existing ScheduleType with optimized cache invalidation
    """
    try:
        schedule_type = ScheduleType.objects.get(pk=pk)
    except ScheduleType.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Schedule type not found"
        }, status=404)

    # Use partial update if PATCH
    partial = request.method == "PATCH"
    serializer = ScheduleTypeDetailSerializer(schedule_type, data=request.data, partial=partial)

    if serializer.is_valid():
        serializer.save()

        # Efficient cache invalidation
        cache.delete('schedule_types_metadata')
        cache.delete_pattern('schedule_types_list_*')

        # Increment cache version
        current_version = cache.get('schedule_types_cache_version', 1)
        cache.set('schedule_types_cache_version', current_version + 1, timeout=None)

        return Response({
            "status": "ok",
            "message": "Schedule type updated successfully",
            "data": serializer.data
        }, status=200)

    return Response({
        "status": "error",
        "message": "Schedule type update failed",
        "errors": serializer.errors
    }, status=400)

@api_view(['DELETE'])
# @throttle_classes([DeleteRateThrottle])
def deactivate_schedule_type(request, pk):
    """
    Soft delete (deactivate) a ScheduleType by setting is_updated=False
    Optimized with cache invalidation
    """
    try:
        schedule_type = ScheduleType.objects.get(pk=pk)
    except ScheduleType.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Schedule type not found"
        }, status=404)

    if not schedule_type.is_updated:
        return Response({
            "status": "error",
            "message": "Schedule type is already deactivated"
        }, status=400)

    # Soft delete (deactivate)
    schedule_type.is_updated = False
    schedule_type.save(update_fields=["is_updated"])

    # Efficient cache invalidation
    cache.delete('schedule_types_metadata')
    cache.delete_pattern('schedule_types_list_*')

    # Increment cache version
    current_version = cache.get('schedule_types_cache_version', 1)
    cache.set('schedule_types_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Schedule type deactivated successfully",
        "data": {
            "id": schedule_type.id,
            "schedule_code": schedule_type.schedule_code,
            "description": schedule_type.description,
            "is_updated": schedule_type.is_updated,
            "doctor": schedule_type.doctor.id
        }
    }, status=200)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def schedule_type_detail(request, pk):
    """
    Retrieve the details of a single ScheduleType by ID
    Only returns active schedule types (is_updated=True)
    """
    try:
        schedule_type = ScheduleType.objects.select_related('doctor').get(pk=pk, is_updated=True)
    except ScheduleType.DoesNotExist:
        return Response({
            "status": "error",
            "message": "Schedule type not found or inactive"
        }, status=404)

    serializer = ScheduleTypeListSerializer(schedule_type)

    return Response({
        "status": "ok",
        "message": "Schedule type details retrieved successfully",
        "data": serializer.data
    }, status=200)