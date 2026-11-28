from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    CurrentUserView,
    LocationListView,
    ShuttleView,
)


urlpatterns = [

    # Authentication
    path(
        "auth/login/",
        TokenObtainPairView.as_view(),
        name="login",
    ),

    path(
        "auth/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

    path(
        "auth/me/",
        CurrentUserView.as_view(),
        name="current-user",
    ),

    # Warehouse
    path(
        "warehouse/locations/",
        LocationListView.as_view(),
        name="warehouse-locations",
    ),

    path(
        "warehouse/shuttle/",
        ShuttleView.as_view(),
        name="shuttle-status",
    ),
]