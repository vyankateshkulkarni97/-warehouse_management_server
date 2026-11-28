from rest_framework import serializers

from .models import User, Pallet, Location, Shuttle


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "role",
            "is_active",
        ]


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