from django.contrib import admin
from django.urls import path, include, re_path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from warehouse.views import health, frontend_view


urlpatterns = [

    # Django Admin

    path("admin/", admin.site.urls),


    # Health Check

    path("health/", health, name="health"),


    # Swagger Documentation

    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema"
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui"
    ),

    path(
        "api/redoc/",
        SpectacularRedocView.as_view(
            url_name="schema"
        ),
        name="redoc"
    ),


    # Backend APIs

    path("api/", include("warehouse.urls")),


    # React Frontend

    path("", frontend_view, name="frontend"),


    # React Router Fallback

    re_path(
        r"^(?!(?:api|admin|static|media|health)(?:/|$))[^.]*$",
        frontend_view,
        name="react-router"
    ),

]