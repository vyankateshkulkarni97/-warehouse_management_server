from datetime import timedelta
from django.shortcuts import render
from django.views.decorators.http import require_safe
from django.db import connection, IntegrityError, transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView, GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound, PermissionDenied
import logging
from rest_framework.exceptions import APIException
logger = logging.getLogger(__name__)

from .models import (
    User,
    Location,
    Shuttle,
    Pallet,
    OccupancyHistory,
)

from .serializers import (
    UserSerializer,
    CreateUserSerializer,
    UpdateUserSerializer,
    ResetPasswordSerializer,
    LocationSerializer,
    ShuttleSerializer,
    DashboardSummarySerializer,
    OccupancyHistorySerializer,
    LoadPalletSerializer,
    UnloadPalletSerializer,
    PalletSerializer,
)

from .permissions import (
    IsWarehouseAdmin,
    IsActiveWarehouseUser,
    CanViewDashboard,
    CanManageStock,
)

from .services import (
    load_pallet,
    unload_pallet,
)

@require_safe
def frontend_view(request):

    return render(request, "index.html")

def check_manageable_user(request, user):

    if user.pk == request.user.pk:
        raise PermissionDenied(
            "You cannot modify your own account here."
        )

    if (
        user.role == User.Role.ADMIN
        or user.is_superuser
        or user.is_staff
    ):
        raise PermissionDenied(
            "Administrator accounts cannot be modified here."
        )


# ================= CURRENT USER =================

class CurrentUserView(GenericAPIView):

    permission_classes = [
        IsActiveWarehouseUser,
    ]

    serializer_class = UserSerializer

    def get(self, request):

        serializer = self.get_serializer(request.user)

        return Response(serializer.data)


# ================= LIST AND CREATE USERS =================

class UserListCreateView(GenericAPIView):

    permission_classes = [
        IsWarehouseAdmin,
    ]

    queryset = User.objects.all().order_by("username")

    def get_serializer_class(self):

        if self.request.method == "POST":
            return CreateUserSerializer

        return UserSerializer

    # ================= LIST USERS =================

    def get(self, request):

        users = self.get_queryset()

        serializer = self.get_serializer(
            users,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    # ================= CREATE USER =================

    def post(self, request):

        serializer = self.get_serializer(
            data=request.data,
        )

        serializer.is_valid(raise_exception=True)

        try:

            with transaction.atomic():
                user = serializer.save()

        except IntegrityError:

            return Response(
                {
                    "username": [
                        "Username already exists."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED,
        )


# ================= UPDATE AND DEACTIVATE USER =================

class UserDetailView(GenericAPIView):

    permission_classes = [
        IsWarehouseAdmin,
    ]

    serializer_class = UpdateUserSerializer

    def get(self, request, pk):

        user = get_object_or_404(User, pk=pk)

        return Response(UserSerializer(user).data)

    @transaction.atomic
    def patch(self, request, pk):

        user = get_object_or_404(
            User.objects.select_for_update(),
            pk=pk,
        )

        check_manageable_user(request, user)

        serializer = self.get_serializer(
            user,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_200_OK,
        )

    @transaction.atomic
    def delete(self, request, pk):

        user = get_object_or_404(
            User.objects.select_for_update(),
            pk=pk,
        )

        check_manageable_user(request, user)

        user.is_active = False

        user.save(
            update_fields=["is_active"],
        )

        return Response(
            status=status.HTTP_204_NO_CONTENT,
        )


# ================= RESET PASSWORD =================

class ResetUserPasswordView(GenericAPIView):

    permission_classes = [
        IsWarehouseAdmin,
    ]

    serializer_class = ResetPasswordSerializer

    @transaction.atomic
    def post(self, request, pk):

        user = get_object_or_404(
            User.objects.select_for_update(),
            pk=pk,
        )

        check_manageable_user(request, user)

        serializer = self.get_serializer(
            data=request.data,
            context={"target_user": user},
        )

        serializer.is_valid(raise_exception=True)

        user.set_password(
            serializer.validated_data["password"]
        )

        user.save(update_fields=["password"])

        return Response(
            {
                "message": "Password reset successfully."
            },
            status=status.HTTP_200_OK,
        )

def health(request):

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        return JsonResponse({
            "status": "ok",
            "database": "connected",
        })

    except Exception:
        return JsonResponse(
            {
                "status": "unavailable",
                "database": "disconnected",
            },
            status=503,
        )


class CurrentUserView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserSerializer(request.user)

        return Response(serializer.data)


class LocationListView(ListAPIView):

    permission_classes = [IsAuthenticated]

    serializer_class = LocationSerializer

    queryset = Location.objects.select_related(
        "pallet"
    ).all()

    pagination_class = None


class ShuttleView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        shuttle = Shuttle.objects.filter(
            identifier="SHUTTLE-001"
        ).first()

        if shuttle is None:
            raise NotFound("Shuttle not configured.")

        serializer = ShuttleSerializer(shuttle)

        return Response(serializer.data)


# ================= DASHBOARD SUMMARY =================

class DashboardSummaryView(GenericAPIView):

    permission_classes = [
        IsAuthenticated,
        CanViewDashboard,
    ]

    serializer_class = DashboardSummarySerializer

    def get(self, request):

        total_capacity = Location.objects.filter(
            is_transfer_point=False
        ).count()

        occupied_count = Pallet.objects.filter(
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        free_count = total_capacity - occupied_count

        utilization = (
            round(
                (occupied_count / total_capacity) * 100,
                2,
            )
            if total_capacity > 0
            else 0
        )

        data = {
            "total_capacity": total_capacity,
            "occupied_count": occupied_count,
            "free_count": free_count,
            "utilization": utilization,
        }

        serializer = self.get_serializer(data)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )


# ================= DASHBOARD HISTORY =================

class DashboardHistoryView(GenericAPIView):

    permission_classes = [
        IsAuthenticated,
        CanViewDashboard,
    ]

    serializer_class = OccupancyHistorySerializer

    def get(self, request):

        today = timezone.localdate()

        start_date = today - timedelta(days=6)

        total_capacity = Location.objects.filter(
            is_transfer_point=False
        ).count()

        current_occupied = Pallet.objects.filter(
            location__isnull=False,
            location__is_transfer_point=False,
        ).count()

        history = dict(
            OccupancyHistory.objects.filter(
                date__gte=start_date,
                date__lt=today,
            ).values_list(
                "date",
                "occupied_count",
            )
        )

        previous_record = (
            OccupancyHistory.objects.filter(
                date__lt=start_date
            )
            .order_by("-date")
            .first()
        )

        last_occupied = (
            previous_record.occupied_count
            if previous_record
            else 0
        )

        results = []

        for index in range(7):

            date = start_date + timedelta(days=index)

            if date == today:

                occupied_count = current_occupied

            else:

                occupied_count = history.get(
                    date,
                    last_occupied,
                )

            results.append({
                "date": date,
                "occupied_count": occupied_count,
                "free_count": (
                    total_capacity - occupied_count
                ),
            })

            last_occupied = occupied_count

        serializer = self.get_serializer(
            results,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

# =====================================================
# LOAD PALLET API
# =====================================================

class LoadPalletView(GenericAPIView):

    permission_classes = [
        IsAuthenticated,
        CanManageStock
    ]

    serializer_class = LoadPalletSerializer

    def post(self, request):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:

            with transaction.atomic():

                # Load pallet into warehouse
                pallet = load_pallet(
                    validated_data=serializer.validated_data,
                    user=request.user
                )

                # Serialize pallet response
                pallet_data = PalletSerializer(pallet).data

                location_code = pallet.location.code

                response_data = {
                    "message": (
                        f"Pallet {pallet.pallet_number} "
                        f"loaded successfully into "
                        f"{location_code}."
                    ),
                    "location": location_code,
                    "pallet": pallet_data
                }

        except APIException as exc:

            logger.warning(
                "Load pallet rejected: %s",
                exc.detail
            )

            raise

        except IntegrityError:

            logger.exception(
                "Database integrity error during pallet loading"
            )

            return Response(
                {
                    "detail": (
                        "Stock operation conflicts with "
                        "existing warehouse data."
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        logger.info(
            "Pallet %s successfully loaded into %s",
            pallet.pallet_number,
            location_code
        )

        return Response(
            response_data,
            status=status.HTTP_201_CREATED
        )


    
class UnloadPalletView(GenericAPIView):

    permission_classes = [
        IsAuthenticated,
        CanManageStock
    ]

    serializer_class = UnloadPalletSerializer

    def post(self, request):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        location_code = (
            serializer.validated_data["location"]
        )

        pallet = unload_pallet(
            validated_data=serializer.validated_data,
            user=request.user
        )

        return Response(
            {
                "message": (
                    f"Pallet {pallet.pallet_number} "
                    f"unloaded successfully from "
                    f"{location_code}."
                ),
                "location": location_code,
                "transfer_point": "A1",
                "pallet_number": pallet.pallet_number,
                "status": "unloaded"
            },
            status=status.HTTP_200_OK
        )

