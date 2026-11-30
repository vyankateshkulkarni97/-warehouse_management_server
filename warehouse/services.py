from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import (
    APIException,
    NotFound,
    ValidationError,
)

from .models import (
    Location,
    Pallet,
    StockMovement,
    OccupancyHistory,
)


class StockConflict(APIException):

    status_code = 409
    default_detail = "Warehouse stock conflict."
    default_code = "stock_conflict"


def lock_warehouse():

    # Serialize stock operations using the A1 row.
    # PostgreSQL supports this row-level lock.
    return Location.objects.select_for_update().get(
        code="A1",
        is_transfer_point=True
    )


def update_occupancy_history():

    occupied_count = Location.objects.filter(
        is_transfer_point=False,
        pallet__isnull=False
    ).count()

    OccupancyHistory.objects.update_or_create(
        date=timezone.localdate(),
        defaults={
            "occupied_count": occupied_count
        }
    )


@transaction.atomic
def load_pallet(validated_data, user):

    lock_warehouse()

    destination = validated_data["destination"]

    location = (
        Location.objects.select_for_update()
        .filter(code=destination)
        .first()
    )

    if location is None:
        raise NotFound(
            "Warehouse location not found."
        )

    if location.is_transfer_point:
        raise ValidationError(
            "Pallets cannot be stored at the transfer point."
        )

    # Check whether destination is occupied
    if Pallet.objects.filter(
        location=location
    ).exists():

        raise StockConflict(
            f"Location {destination} is already occupied."
        )

    # Check duplicate active pallet number
    if Pallet.objects.filter(
        pallet_number=validated_data["pallet_number"],
        location__isnull=False
    ).exists():

        raise StockConflict(
            "This pallet number already exists in the warehouse."
        )

    # Check duplicate active barcode
    if Pallet.objects.filter(
        barcode=validated_data["barcode"],
        location__isnull=False
    ).exists():

        raise StockConflict(
            "This barcode already exists in the warehouse."
        )

    # Create pallet
    pallet = Pallet.objects.create(
        pallet_number=validated_data["pallet_number"],
        barcode=validated_data["barcode"],
        product_name=validated_data["product_name"],
        quantity=validated_data["quantity"],
        location=location
    )

    # Record stock movement
    StockMovement.objects.create(
        pallet=pallet,
        location=location,
        operation=StockMovement.Operation.LOAD,
        performed_by=user
    )

    # Update dashboard history
    update_occupancy_history()

    return pallet


@transaction.atomic
def unload_pallet(validated_data, user):

    lock_warehouse()

    location_code = validated_data["location"]

    location = (
        Location.objects.select_for_update()
        .filter(code=location_code)
        .first()
    )

    if location is None:
        raise NotFound(
            "Warehouse location not found."
        )

    if location.is_transfer_point:
        raise ValidationError(
            "Cannot unload from the transfer point."
        )

    pallet = (
        Pallet.objects.select_for_update()
        .filter(location=location)
        .first()
    )

    if pallet is None:
        raise StockConflict(
            f"Location {location_code} is already empty."
        )

    # Record unload operation
    StockMovement.objects.create(
        pallet=pallet,
        location=location,
        operation=StockMovement.Operation.UNLOAD,
        performed_by=user
    )

    # Remove pallet from active warehouse stock
    pallet.location = None
    pallet.unloaded_at = timezone.now()

    pallet.save(
        update_fields=[
            "location",
            "unloaded_at"
        ]
    )

    # Update dashboard history
    update_occupancy_history()

    return pallet