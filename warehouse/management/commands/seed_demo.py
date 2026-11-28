import os
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from warehouse.models import (
    User,
    Location,
    Pallet,
    StockMovement,
    OccupancyHistory,
    Shuttle,
)


class Command(BaseCommand):

    help = "Create reproducible warehouse demonstration data"

    @transaction.atomic
    def handle(self, *args, **options):

        accounts = [
            ("ADMIN", User.Role.ADMIN),
            ("AUDITOR", User.Role.AUDITOR),
            ("TECHNICIAN", User.Role.TECHNICIAN),
        ]

        credentials = []

        # Validate credentials before creating records.
        for prefix, role in accounts:

            username = os.getenv(f"EVAL_{prefix}_USERNAME")
            password = os.getenv(f"EVAL_{prefix}_PASSWORD")

            if not username or not password:
                raise CommandError(
                    f"Missing EVAL_{prefix} credentials"
                )

            if not 12 <= len(password) <= 128:
                raise CommandError(
                    f"Invalid password length for {prefix}"
                )

            if any(char.isspace() for char in password):
                raise CommandError(
                    f"Password must not contain whitespace: {prefix}"
                )

            try:
                validate_password(
                    password,
                    user=User(username=username),
                )
            except ValidationError as exc:
                raise CommandError(
                    f"Invalid password for {prefix}: {exc}"
                )

            credentials.append(
                (username, password, role)
            )

        if len({item[0] for item in credentials}) != 3:
            raise CommandError(
                "Demo usernames must be different"
            )

        if len({item[1] for item in credentials}) != 3:
            raise CommandError(
                "Demo passwords must be different"
            )

        # Create or update demo users.
        for username, password, role in credentials:

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role},
            )

            if not created and (
                user.role != role or user.is_superuser
            ):
                raise CommandError(
                    f"Existing account conflict: {username}"
                )

            user.role = role
            user.is_active = True

            if not user.check_password(password):
                user.set_password(password)

            user.save()

        self.stdout.write(
            self.style.SUCCESS("Demo users configured")
        )

        # Create the 5x5 warehouse grid.
        for row in range(1, 6):

            for column in "ABCDE":

                code = f"{column}{row}"

                Location.objects.get_or_create(
                    code=code,
                    defaults={
                        "row": row,
                        "column": column,
                        "is_transfer_point": code == "A1",
                    },
                )

        self.stdout.write(
            self.style.SUCCESS("25 locations configured")
        )

        # Create the single shuttle.
        Shuttle.objects.get_or_create(
            identifier="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.AVAILABLE,
                "battery_percentage": 85,
            },
        )

        # Seed stock only on an unused warehouse database.
        fresh_warehouse = (
            not Pallet.objects.exists()
            and not StockMovement.objects.exists()
            and not OccupancyHistory.objects.exists()
        )

        if fresh_warehouse:

            sample_locations = [
                "B1", "D1", "B2", "C2", "E2",
                "A3", "D3", "C4", "E4", "B5",
            ]

            products = [
                "Electronic Components",
                "Industrial Tools",
                "Packaging Materials",
                "Machine Components",
                "Electrical Equipment",
            ]

            for index, code in enumerate(
                sample_locations,
                start=1,
            ):

                location = Location.objects.get(code=code)

                Pallet.objects.create(
                    pallet_number=f"PLT-{1000 + index}",
                    barcode=f"8901234567{100 + index}",
                    product_name=products[
                        (index - 1) % len(products)
                    ],
                    quantity=index * 10,
                    location=location,
                )

            today = timezone.localdate()

            historical_counts = [8, 12, 15, 13, 18, 14]

            for index, count in enumerate(historical_counts):

                date = today - timedelta(days=6 - index)

                OccupancyHistory.objects.create(
                    date=date,
                    occupied_count=count,
                )

            OccupancyHistory.objects.create(
                date=today,
                occupied_count=10,
            )

            self.stdout.write(
                self.style.SUCCESS(
                    "Sample stock and history created"
                )
            )

        else:

            self.stdout.write(
                "Existing warehouse data preserved"
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo setup completed successfully"
            )
        )
