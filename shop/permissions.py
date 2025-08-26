from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsOwnerOrReadOnly(BasePermission):
    """Only owners can modify; others can read."""
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = getattr(obj, "user", None)
        if user is None and hasattr(obj, "order"):
            # For Suborder -> Order.user
            user = getattr(obj.order, "user", None)
        return user == request.user