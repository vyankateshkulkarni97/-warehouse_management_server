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