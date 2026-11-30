from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers

from .models import User,Pallet, Location, Shuttle



def validate_user_password(password, user):

    if not 12 <= len(password) <= 128:
        raise serializers.ValidationError(
            "Password must contain 12 to 128 characters."
        )

    if any(character.isspace() for character in password):
        raise serializers.ValidationError(
            "Password must not contain whitespace."
        )

    try:
        validate_password(password, user=user)

    except DjangoValidationError as exc:
        raise serializers.ValidationError(exc.messages)


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "role",
            "is_active",
        ]

        read_only_fields = fields


class CreateUserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    role = serializers.ChoiceField(
        choices=[
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ]
    )

    email = serializers.EmailField(
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = User

        fields = [
            "id",
            "username",
            "email",
            "password",
            "role",
            "is_active",
        ]

        read_only_fields = [
            "id",
            "is_active",
        ]

    def validate(self, attrs):

        user = User(
            username=attrs["username"],
            email=attrs.get("email", ""),
            role=attrs["role"],
        )

        try:
            validate_user_password(
                attrs["password"],
                user,
            )

        except serializers.ValidationError as exc:
            raise serializers.ValidationError({
                "password": exc.detail
            })

        return attrs

    def create(self, validated_data):

        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            is_active=True,
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )


class UpdateUserSerializer(serializers.ModelSerializer):

    role = serializers.ChoiceField(
        choices=[
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ],
        required=False,
    )

    class Meta:
        model = User

        fields = [
            "role",
            "is_active",
        ]


class ResetPasswordSerializer(serializers.Serializer):

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
        max_length=128,
    )

    def validate_password(self, value):

        user = self.context["target_user"]

        validate_user_password(value, user)

        return value



class PalletSerializer(serializers.ModelSerializer):

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "loaded_at",
        ]
        read_only_fields = fields


class LocationSerializer(serializers.ModelSerializer):

    pallet = PalletSerializer(read_only=True)

    status = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = [
            "id",
            "code",
            "row",
            "column",
            "is_transfer_point",
            "status",
            "pallet",
        ]

    def get_status(self, obj):

        if obj.is_transfer_point:
            return "transfer"

        if hasattr(obj, "pallet"):
            return "occupied"

        return "free"


class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle
        fields = [
            "identifier",
            "status",
            "battery_percentage",
        ]

class DashboardSummarySerializer(serializers.Serializer):

    total_capacity = serializers.IntegerField()
    occupied_count = serializers.IntegerField()
    free_count = serializers.IntegerField()
    utilization = serializers.FloatField()


class OccupancyHistorySerializer(serializers.Serializer):

    date = serializers.DateField()
    occupied_count = serializers.IntegerField()
    free_count = serializers.IntegerField()

# =====================================================
# LOAD PALLET SERIALIZER
# =====================================================

class LoadPalletSerializer(serializers.Serializer):

    pallet_number = serializers.CharField(
        max_length=50,
        required=True,
        trim_whitespace=True
    )

    barcode = serializers.CharField(
        max_length=100,
        required=True,
        trim_whitespace=True
    )

    product_name = serializers.CharField(
        max_length=200,
        required=True,
        trim_whitespace=True
    )

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=2147483647,
        required=True
    )

    destination = serializers.CharField(
        max_length=2,
        required=True
    )

    def validate_destination(self, value):

        value = value.strip().upper()

        valid_locations = {
            f"{column}{row}"
            for column in "ABCDE"
            for row in range(1, 6)
        }

        if value not in valid_locations:
            raise serializers.ValidationError(
                "Invalid warehouse location."
            )

        if value == "A1":
            raise serializers.ValidationError(
                "A1 is a transfer point and cannot store pallets."
            )

        return value


# =====================================================
# UNLOAD PALLET SERIALIZER
# =====================================================

class UnloadPalletSerializer(serializers.Serializer):

    location = serializers.CharField(
        max_length=2,
        required=True
    )

    def validate_location(self, value):

        value = value.strip().upper()

        valid_locations = {
            f"{column}{row}"
            for column in "ABCDE"
            for row in range(1, 6)
        }

        if value not in valid_locations:
            raise serializers.ValidationError(
                "Invalid warehouse location."
            )

        if value == "A1":
            raise serializers.ValidationError(
                "Cannot unload a pallet from the transfer point."
            )

        return value