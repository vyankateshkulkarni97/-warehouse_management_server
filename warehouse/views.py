from django.db import connection
from django.http import JsonResponse

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound

from .models import Location, Shuttle
from .serializers import (
    UserSerializer,
    LocationSerializer,
    ShuttleSerializer,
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