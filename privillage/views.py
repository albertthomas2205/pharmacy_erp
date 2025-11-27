# views.py
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
import hashlib
from .models import RoleModulePrivilege,RoleSubModulePrivilege,RoleFunctionalityPrivilege
from .serializers import (RoleModulePrivilegeDetailSerializer,RoleModulePrivilegeListSerializer,RoleSubModulePrivilegeDetailSerializer,RoleSubModulePrivilegeListSerializer,
                          RoleFunctionalityPrivilegeDetailSerializer,RoleFunctionalityPrivilegeListSerializer,RoleSubModulePrivilegeFormattedSerializer,RoleSubModulePrivilegeSerializer)
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from accounts.pagination import OptimizedLoopingAdPagination
from django.db.models import Q
from module.models import SubModule,FunctionDefinition,FunctionalityFunctionDefinition,Functionality
from module.serializers import SubModuleListSerializer1,FunctionDefinitionSerializer,FunctionalityListSerializer1,FunctionalityFunctionDefinitionSerializer

# Rate limiting
# class BurstRateThrottle(UserRateThrottle):
#     scope = 'burst'

# class SustainedRateThrottle(UserRateThrottle):
#     scope = 'sustained'

@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_role_module_privilege(request):
    """
    Create or update RoleModulePrivilege.
    If role+module already exists, update instead of creating a duplicate.
    """
    role_id = request.data.get("role")
    module_id = request.data.get("module")

    if not role_id or not module_id:
        return Response({
            "status": "error",
            "message": "Role and Module are required."
        }, status=status.HTTP_400_BAD_REQUEST)

    # Separate privilege flags from role/module
    privilege_data = {
        "can_view": request.data.get("can_view", False),
        "can_add": request.data.get("can_add", False),
        "can_edit": request.data.get("can_edit", False),
        "can_delete": request.data.get("can_delete", False),
    }

    # ✅ Update existing or create new
    privilege, created = RoleModulePrivilege.objects.update_or_create(
        role_id=role_id,
        module_id=module_id,
        defaults=privilege_data
    )

    # Cache invalidation
    cache.delete('role_module_privileges_metadata')
    cache.delete_pattern('role_module_privileges_list_*')

    current_version = cache.get('role_module_privileges_cache_version', 1)
    cache.set('role_module_privileges_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Role-Module privilege saved successfully" if created else "Role-Module privilege updated successfully",
        "data": RoleModulePrivilegeDetailSerializer(privilege).data
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)



@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_role_module_privileges(request):
    """
    Optimized listing of Role-Module privileges with caching.
    Supports search by role/module name, filter by role_id,
    pagination, and returns role/module names.
    """
    search_query = request.query_params.get('search', '').strip()
    role_id = request.query_params.get('role_id')  # ✅ new filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # 🔑 Create unique cache key (include role_id)
    cache_key_data = f"role_module_privileges_{search_query}_{role_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()

    cache_version = cache.get('role_module_privileges_cache_version', 1)
    versioned_cache_key = f"role_module_privileges_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Role-Module privileges retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # ✅ Base queryset
    queryset = RoleModulePrivilege.objects.select_related("role", "module").only(
        "id", "role", "module",
        "can_view", "can_add", "can_edit", "can_delete",
        "created_at"
    )

    # 🔍 Apply role_id filter
    if role_id:
        queryset = queryset.filter(role_id=role_id)

    # 🔍 Apply search filter
    if search_query:
        queryset = queryset.filter(
            Q(role__name__icontains=search_query) |
            Q(module__name__icontains=search_query)
        )

    # 📄 Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoleModulePrivilegeListSerializer(page, many=True)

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

    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Role-Module privileges retrieved successfully",
        "data": cache_data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_role_submodule_privilege(request):
    """
    Create or update RoleSubModulePrivilege.
    If role+submodule already exists, update instead of creating a duplicate.
    """
    role_id = request.data.get("role")
    submodule_id = request.data.get("submodule")

    if not role_id or not submodule_id:
        return Response({
            "status": "error",
            "message": "Role and Submodule are required."
        }, status=status.HTTP_400_BAD_REQUEST)

    # Separate privilege flags from role/submodule
    privilege_data = {
        "can_view": request.data.get("can_view", True),
        "can_add": request.data.get("can_add", False),
        "can_edit": request.data.get("can_edit", False),
        "can_delete": request.data.get("can_delete", False),
    }

    # ✅ Update existing or create new
    privilege, created = RoleSubModulePrivilege.objects.update_or_create(
        role_id=role_id,
        submodule_id=submodule_id,
        defaults=privilege_data
    )

    # Cache invalidation
    cache.delete('role_submodule_privileges_metadata')
    cache.delete_pattern('role_submodule_privileges_list_*')

    current_version = cache.get('role_submodule_privileges_cache_version', 1)
    cache.set('role_submodule_privileges_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Role-Submodule privilege saved successfully" if created else "Role-Submodule privilege updated successfully",
        "data": RoleSubModulePrivilegeDetailSerializer(privilege).data
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_role_submodule_privileges(request):
    """
    Optimized listing of Role-SubModule privileges with caching.
    Supports search by role/module/submodule name, filter by role_id, module_id, or submodule_id,
    pagination, and returns role/module/submodule names.
    """
    search_query = request.query_params.get('search', '').strip()
    role_id = request.query_params.get('role_id')
    module_id = request.query_params.get('module_id')   # filter by module via submodule
    submodule_id = request.query_params.get('submodule_id')  # ✅ new filter
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # 🔑 Create unique cache key
    cache_key_data = f"role_submodule_privileges_{search_query}_{role_id}_{module_id}_{submodule_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('role_submodule_privileges_cache_version', 1)
    versioned_cache_key = f"role_submodule_privileges_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Role-SubModule privileges retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # ✅ Base queryset
    queryset = RoleSubModulePrivilege.objects.select_related(
        "role", "submodule", "submodule__module"
    ).only(
        "id", "role", "submodule", "submodule__module",
        "can_view", "can_add", "can_edit", "can_delete",
        "created_at"
    )

    # 🔍 Apply role_id filter
    if role_id and role_id.isdigit():
        queryset = queryset.filter(role_id=int(role_id))

    # 🔍 Apply module_id filter through submodule
    if module_id and module_id.isdigit():
        queryset = queryset.filter(submodule__module_id=int(module_id))

    # 🔍 ✅ Apply submodule_id filter
    if submodule_id:
        # allow multiple submodule IDs separated by commas
        submodule_ids = [int(sid) for sid in submodule_id.split(',') if sid.strip().isdigit()]
        if submodule_ids:
            queryset = queryset.filter(submodule_id__in=submodule_ids)

    # 🔍 Apply search filter
    if search_query:
        queryset = queryset.filter(
            Q(role__name__icontains=search_query) |
            Q(submodule__name__icontains=search_query) |
            Q(submodule__module__name__icontains=search_query)
        )

    # 📄 Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoleSubModulePrivilegeListSerializer(page, many=True)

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

    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Role-SubModule privileges retrieved successfully",
        "data": cache_data
    }, status=status.HTTP_200_OK)



@api_view(['POST'])
# @throttle_classes([BurstRateThrottle])
def create_role_functionality_privilege(request):
    """
    Create or update RoleFunctionalityPrivilege.
    If role+functionality already exists, update instead of creating a duplicate.
    """
    role_id = request.data.get("role")
    functionality_id = request.data.get("functionality")

    if not role_id or not functionality_id:
        return Response({
            "status": "error",
            "message": "Role and Functionality are required."
        }, status=status.HTTP_400_BAD_REQUEST)

    # Separate privilege flags from role/functionality
    privilege_data = {
        "can_view": request.data.get("can_view", False),
        "can_add": request.data.get("can_add", False),
        "can_edit": request.data.get("can_edit", False),
        "can_delete": request.data.get("can_delete", False),
    }

    # ✅ Update existing or create new
    privilege, created = RoleFunctionalityPrivilege.objects.update_or_create(
        role_id=role_id,
        functionality_id=functionality_id,
        defaults=privilege_data
    )

    # Cache invalidation
    cache.delete('role_functionality_privileges_metadata')
    cache.delete_pattern('role_functionality_privileges_list_*')

    current_version = cache.get('role_functionality_privileges_cache_version', 1)
    cache.set('role_functionality_privileges_cache_version', current_version + 1, timeout=None)

    return Response({
        "status": "ok",
        "message": "Role-Functionality privilege saved successfully" if created else "Role-Functionality privilege updated successfully",
        "data": RoleFunctionalityPrivilegeDetailSerializer(privilege).data
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_role_functionality_privileges(request):
    """
    Optimized listing of Role-Functionality privileges with caching.
    Supports search by role/module/submodule/functionality name,
    filter by role_id, module_id, submodule_id, pagination,
    and returns all names.
    """
    search_query = request.query_params.get('search', '').strip()
    role_id = request.query_params.get('role_id')
    module_id = request.query_params.get('module_id')  # filter via functionality.submodule.module
    submodule_id = request.query_params.get('submodule_id')  # filter via functionality.submodule
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # 🔑 Unique cache key
    cache_key_data = f"role_functionality_privileges_{search_query}_{role_id}_{module_id}_{submodule_id}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()

    cache_version = cache.get('role_functionality_privileges_cache_version', 1)
    versioned_cache_key = f"role_functionality_privileges_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Role-Functionality privileges retrieved successfully (cached)",
            "data": cached_data
        }, status=status.HTTP_200_OK)

    # ✅ Base queryset
    queryset = RoleFunctionalityPrivilege.objects.select_related(
        "role", "functionality", "functionality__submodule", "functionality__submodule__module"
    ).only(
        "id", "role", "functionality", "functionality__submodule", "functionality__submodule__module",
        "can_view", "can_add", "can_edit", "can_delete",
        "created_at"
    )

    # 🔍 Apply filters
    if role_id:
        queryset = queryset.filter(role_id=role_id)
    if module_id:
        queryset = queryset.filter(functionality__submodule__module_id=module_id)
    if submodule_id:
        queryset = queryset.filter(functionality__submodule_id=submodule_id)

    # 🔍 Search filter
    if search_query:
        queryset = queryset.filter(
            Q(role__name__icontains=search_query) |
            Q(functionality__name__icontains=search_query) |
            Q(functionality__submodule__name__icontains=search_query) |
            Q(functionality__submodule__module__name__icontains=search_query)
        )

    # 📄 Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoleFunctionalityPrivilegeListSerializer(page, many=True)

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

    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Role-Functionality privileges retrieved successfully",
        "data": cache_data
    }, status=status.HTTP_200_OK)





@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def get_role_privileges(request, role_id):
    """
    Get all privileges for a role (modules, submodules, functionalities)
    with pagination only (no caching). Includes submodules even if
    RoleSubModulePrivilege does not exist yet (fills defaults).
    """
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # ----------------------------
    # Module privileges
    # ----------------------------
    module_qs = (
        RoleModulePrivilege.objects.filter(role_id=role_id,module__is_active=True)
        .select_related("module")
        .order_by("created_at")
    )
    module_paginator = OptimizedLoopingAdPagination()
    module_page = module_paginator.paginate_queryset(module_qs, request)
    module_data = module_paginator.get_paginated_response(
        RoleModulePrivilegeListSerializer(module_page, many=True).data
    ).data

    # ----------------------------
    # Submodule privileges
    # ----------------------------
    # 1️⃣ All modules this role has access to
    module_ids = module_qs.values_list('module_id', flat=True)


    # 2️⃣ All submodules for these modules
    submodules = SubModule.objects.filter(module_id__in=module_ids).select_related('module')

    # 3️⃣ Existing privileges
    existing_privs = RoleSubModulePrivilege.objects.filter(role_id=role_id)
    priv_dict = {p.submodule_id: p for p in existing_privs}

    # 4️⃣ Merge submodules with privileges (fill defaults)
    submodule_data_list = []
    for sub in submodules:
        priv = priv_dict.get(sub.id)
        submodule_data_list.append({
            "id": priv.id if priv else None,
            "role": role_id,
            "role_name": priv.role.name if priv else "",  # fallback empty string
            "submodule": sub.id,
            "submodule_name": sub.name,
            "module_name": sub.module.name,
            "can_view": priv.can_view if priv else False,
            "can_add": priv.can_add if priv else False,
            "can_edit": priv.can_edit if priv else False,
            "can_delete": priv.can_delete if priv else False,
            "created_at": priv.created_at if priv else None
        })

    # 5️⃣ Paginate
    submodule_paginator = OptimizedLoopingAdPagination()
    submodule_page = submodule_paginator.paginate_queryset(submodule_data_list, request)
    submodule_data = submodule_paginator.get_paginated_response(submodule_page).data

    # ----------------------------
    # Functionality privileges
    # ----------------------------
    functionality_qs = (
        RoleFunctionalityPrivilege.objects.filter(role_id=role_id)
        .select_related("functionality__submodule__module")
        .order_by("created_at")
    )
    functionality_paginator = OptimizedLoopingAdPagination()
    functionality_page = functionality_paginator.paginate_queryset(functionality_qs, request)
    functionality_data = functionality_paginator.get_paginated_response(
        RoleFunctionalityPrivilegeListSerializer(functionality_page, many=True).data
    ).data

    # ----------------------------
    # Final response
    # ----------------------------
    data = {
        "modules": module_data,
        "submodules": submodule_data,
        "functionalities": functionality_data
    }

    return Response({
        "status": "ok",
        "message": "Privileges retrieved successfully",
        "data": data
    })

@api_view(['GET'])
# @throttle_classes([SustainedRateThrottle])
def list_submodule_form_privileges(request):
    """
    List Role-SubModule privileges in nested format with caching.
    Supports search by role/module/submodule name,
    filtering by role_id, module_id, submodule_id,
    pagination, and returns nested privileges.
    """
    search_query = request.query_params.get('search', '').strip()
    role_id = request.query_params.get('role_id')
    module_id = request.query_params.get('module_id')
    submodule_param = request.query_params.get('submodule_id')  # single or comma-separated
    page_number = request.query_params.get('page', 1)
    page_size = request.query_params.get('page_size', 20)

    # 🔑 Unique cache key
    cache_key_data = f"role_submodule_privileges_{search_query}_{role_id}_{module_id}_{submodule_param}_{page_number}_{page_size}"
    cache_key = hashlib.md5(cache_key_data.encode()).hexdigest()
    cache_version = cache.get('role_submodule_privileges_cache_version', 1)
    versioned_cache_key = f"role_submodule_privileges_{cache_version}_{cache_key}"

    cached_data = cache.get(versioned_cache_key)
    if cached_data:
        return Response({
            "status": "ok",
            "message": "Role-SubModule privileges retrieved successfully (cached)",
            "data": cached_data
        }, status=200)

    # Base queryset
    queryset = RoleSubModulePrivilege.objects.select_related(
        "role", "submodule", "submodule__module"
    ).only(
        "id", "role", "submodule", "submodule__module",
        "can_view", "can_add", "can_edit", "can_delete",
        "created_at"
    )

    # Apply filters
    if role_id and role_id.isdigit():
        queryset = queryset.filter(role_id=int(role_id))

    if module_id and module_id.isdigit():
        queryset = queryset.filter(submodule__module_id=int(module_id))

    # ✅ Submodule filter (supports multiple comma-separated IDs)
    if submodule_param:
        try:
            submodule_ids = [int(sid.strip()) for sid in submodule_param.split(",") if sid.strip().isdigit()]
            if submodule_ids:
                queryset = queryset.filter(submodule_id__in=submodule_ids)
        except ValueError:
            pass  # ignore invalid input

    # Search filter
    if search_query:
        queryset = queryset.filter(
            Q(role__name__icontains=search_query) |
            Q(submodule__name__icontains=search_query) |
            Q(submodule__module__name__icontains=search_query)
        )

    # Pagination
    paginator = OptimizedLoopingAdPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = RoleSubModulePrivilegeFormattedSerializer(page, many=True)

    response_data = paginator.get_paginated_response(serializer.data).data

    cache_data = {
        "pagination": {
            "count": response_data["count"],
            "total_pages": response_data["total_pages"],
            "current_page": response_data["current_page"],
            "page_size": response_data["page_size"],
            "next": response_data["next"],
            "previous": response_data["previous"]
        },
        "results": response_data["results"]
    }

    cache.set(versioned_cache_key, cache_data, timeout=180)

    return Response({
        "status": "ok",
        "message": "Role-SubModule privileges retrieved successfully",
        "data": cache_data
    }, status=200)



@api_view(["GET"])
def combined_submodule_data(request):
    """
    Returns SubModules, Function Definitions, and RoleSubModule Privileges together.
    You can also filter by submodule_id (optional).
    """
    submodule_id = request.query_params.get("submodule_id")
    role_id = request.query_params.get("role_id")

    # 🔹 Base querysets
    submodules = SubModule.objects.all()
    functions = FunctionDefinition.objects.all()
    privileges = RoleSubModulePrivilege.objects.select_related("role", "submodule", "submodule__module")

    # 🔍 Apply filters
    if submodule_id:
        submodules = submodules.filter(id=submodule_id)
        functions = functions.filter(submodule_id=submodule_id)
        privileges = privileges.filter(submodule_id=submodule_id)

    if role_id:
        privileges = privileges.filter(role_id=role_id)

    # 🔹 Serialize data
    submodules_data = SubModuleListSerializer1(submodules, many=True).data
    functions_data = FunctionDefinitionSerializer(functions, many=True).data
    privileges_data = RoleSubModulePrivilegeSerializer(privileges, many=True).data

    # 🔹 Response
    return Response({
        "status": "ok",
        "message": "Submodule-related data retrieved successfully",
        "data": {
             "role_privileges": privileges_data,
            "submodules": submodules_data,
            "function_definitions": functions_data,
           
        }
    }, status=status.HTTP_200_OK)



@api_view(["GET"])
def combined_functionality_data(request):
    """
    Returns Functionalities, Function Definitions, and RoleFunctionality Privileges together.
    Optional filters: functionality_id, role_id.
    """
    functionality_id = request.query_params.get("functionality_id")
    role_id = request.query_params.get("role_id")

    # 🔹 Base querysets
    functionalities = Functionality.objects.select_related("submodule", "submodule__module").all()
    function_definitions = FunctionalityFunctionDefinition.objects.select_related("functionality").all()
    privileges = RoleFunctionalityPrivilege.objects.select_related(
        "role", "functionality", "functionality__submodule", "functionality__submodule__module"
    )

    # 🔍 Apply filters
    if functionality_id:
        functionalities = functionalities.filter(id=functionality_id)
        function_definitions = function_definitions.filter(functionality_id=functionality_id)
        privileges = privileges.filter(functionality_id=functionality_id)

    if role_id:
        privileges = privileges.filter(role_id=role_id)

    # 🔹 Serialize data
    functionality_data = FunctionalityListSerializer1(functionalities, many=True).data
    function_def_data = FunctionalityFunctionDefinitionSerializer(function_definitions, many=True).data
    privilege_data = RoleFunctionalityPrivilegeListSerializer(privileges, many=True).data

    # 🔹 Response
    return Response({
        "status": "ok",
        "message": "Functionality-related data retrieved successfully",
        "data": {
            "role_privileges": privilege_data,
            "functionalities": functionality_data,
            "function_definitions": function_def_data,
        }
    }, status=status.HTTP_200_OK)
