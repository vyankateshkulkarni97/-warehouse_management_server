from rest_framework.permissions import BasePermission

from .models import User

class IsActiveWarehouseUser(BasePermission):

    message = "An active warehouse account is required."

    def has_permission(self, request, view):
        user = request.user

        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.role in User.Role.values
        )

class IsWarehouseAdmin(BasePermission):

    message = "Administrator access is required."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class CanManageStock(BasePermission):

    message = "Stock operation access is required."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in [
                User.Role.ADMIN,
                User.Role.TECHNICIAN,
            ]
        )


class CanViewDashboard(BasePermission):

    message = "Dashboard access is required."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in [
                User.Role.ADMIN,
                User.Role.AUDITOR,
            ]
        )