from django.utils import timezone

from warehouse.models import (
    Pallet,
    OccupancyHistory,
)


def update_occupancy_history():

    occupied_count = Pallet.objects.filter(
        location__isnull=False,
        location__is_transfer_point=False,
    ).count()

    OccupancyHistory.objects.update_or_create(
        date=timezone.localdate(),
        defaults={
            "occupied_count": occupied_count,
        },
    )

    return occupied_count