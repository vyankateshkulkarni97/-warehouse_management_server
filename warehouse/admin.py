from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    User,
    Location,
    Pallet,
    StockMovement,
    OccupancyHistory,
    Shuttle,
)


@admin.register(User)
class WarehouseUserAdmin(UserAdmin):

    list_display = (
        "username",
        "role",
        "is_active",
        "is_staff",
    )

    list_filter = (
        "role",
        "is_active",
        "is_staff",
    )

    fieldsets = UserAdmin.fieldsets + (
        ("Warehouse Role", {"fields": ("role",)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Warehouse Role", {"fields": ("role",)}),
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "row",
        "column",
        "is_transfer_point",
    )


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):

    list_display = (
        "pallet_number",
        "barcode",
        "product_name",
        "quantity",
        "location",
        "loaded_at",
        "unloaded_at",
    )

    search_fields = (
        "pallet_number",
        "barcode",
        "product_name",
    )

    readonly_fields = (
        "loaded_at",
        "unloaded_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):

    list_display = (
        "pallet",
        "operation",
        "location",
        "performed_by",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(OccupancyHistory)
admin.site.register(Shuttle)