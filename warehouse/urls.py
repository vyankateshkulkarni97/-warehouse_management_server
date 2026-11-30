from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    CurrentUserView,
    LocationListView,
    ShuttleView,
    DashboardSummaryView,
    DashboardHistoryView,
    UserListCreateView,
    UserDetailView,
    ResetUserPasswordView,
    LoadPalletView,
    UnloadPalletView,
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
    path(
    "users/",
    UserListCreateView.as_view(),
    name="user-list-create",
    ),

    path(
        "users/<int:pk>/",
        UserDetailView.as_view(),
        name="user-detail",
    ),

    path(
        "users/<int:pk>/reset-password/",
        ResetUserPasswordView.as_view(),
        name="user-reset-password",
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
    path(
        "dashboard/summary/",
        DashboardSummaryView.as_view(),
        name="dashboard-summary",
    ),

    path(
        "dashboard/history/",
        DashboardHistoryView.as_view(),
        name="dashboard-history",
    ),
    path(
    "warehouse/load/",
    LoadPalletView.as_view(),
    name="warehouse-load"
    ),

    path(
        "warehouse/unload/",
        UnloadPalletView.as_view(),
        name="warehouse-unload"
    ),
]