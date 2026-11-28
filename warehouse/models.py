
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


# ================= USER =================

class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        AUDITOR = "auditor", "Auditor"
        TECHNICIAN = "technician", "Technician"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.AUDITOR,
    )

    def __str__(self):
        return f"{self.username} ({self.role})"


# ================= LOCATION =================

class Location(models.Model):

    code = models.CharField(
        max_length=2,
        unique=True,
    )

    row = models.PositiveSmallIntegerField()

    column = models.CharField(max_length=1)

    is_transfer_point = models.BooleanField(default=False)

    class Meta:
        ordering = ["row", "column"]

        constraints = [
            models.UniqueConstraint(
                fields=["row", "column"],
                name="unique_warehouse_position",
            ),

            models.CheckConstraint(
                condition=Q(row__gte=1, row__lte=5),
                name="valid_warehouse_row",
            ),

            models.CheckConstraint(
                condition=Q(column__in=["A", "B", "C", "D", "E"]),
                name="valid_warehouse_column",
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        code="A1",
                        row=1,
                        column="A",
                        is_transfer_point=True,
                    )
                    |
                    (
                        ~Q(code="A1")
                        & ~Q(row=1, column="A")
                        & Q(is_transfer_point=False)
                    )
                ),
                name="valid_transfer_point",
            ),
        ]

    def __str__(self):
        return self.code


# ================= PALLET =================

class Pallet(models.Model):

    pallet_number = models.CharField(max_length=50)

    barcode = models.CharField(max_length=100)

    product_name = models.CharField(max_length=200)

    quantity = models.PositiveIntegerField()

    location = models.OneToOneField(
        Location,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pallet",
    )

    loaded_at = models.DateTimeField(auto_now_add=True)

    unloaded_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-loaded_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="positive_pallet_quantity",
            ),

            models.UniqueConstraint(
                fields=["pallet_number"],
                condition=Q(location__isnull=False),
                name="unique_active_pallet_number",
            ),

            models.UniqueConstraint(
                fields=["barcode"],
                condition=Q(location__isnull=False),
                name="unique_active_barcode",
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        location__isnull=False,
                        unloaded_at__isnull=True,
                    )
                    |
                    Q(
                        location__isnull=True,
                        unloaded_at__isnull=False,
                    )
                ),
                name="consistent_pallet_stock_state",
            ),
        ]

    @property
    def is_active(self):
        return self.location_id is not None

    def __str__(self):
        return self.pallet_number


# ================= STOCK MOVEMENT =================

class StockMovement(models.Model):

    class Operation(models.TextChoices):
        LOAD = "load", "Load"
        UNLOAD = "unload", "Unload"

    pallet = models.ForeignKey(
        Pallet,
        on_delete=models.PROTECT,
        related_name="movements",
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
    )

    operation = models.CharField(
        max_length=10,
        choices=Operation.choices,
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.operation} - {self.pallet.pallet_number}"


# ================= OCCUPANCY HISTORY =================

class OccupancyHistory(models.Model):

    date = models.DateField(unique=True)

    occupied_count = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["date"]

        constraints = [
            models.CheckConstraint(
                condition=Q(
                    occupied_count__gte=0,
                    occupied_count__lte=24,
                ),
                name="valid_occupancy_count",
            ),
        ]

    @property
    def free_count(self):
        return 24 - self.occupied_count

    def __str__(self):
        return f"{self.date} - {self.occupied_count}"


# ================= SHUTTLE =================

class Shuttle(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        BUSY = "busy", "Busy"
        OFFLINE = "offline", "Offline"
        MAINTENANCE = "maintenance", "Maintenance"

    identifier = models.CharField(
        max_length=50,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

    battery_percentage = models.PositiveSmallIntegerField(
        default=100,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    battery_percentage__gte=0,
                    battery_percentage__lte=100,
                ),
                name="valid_shuttle_battery",
            ),
        ]

    def __str__(self):
        return self.identifier
