from django.contrib.auth.models import User
from rest_framework import serializers
from .models import (
Profile, 
Seller, 
Manufacturer, 
Category, 
Sale,
Product, 
Variant, 
Item, 
Cart, 
Order, 
Suborder
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name"]


class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Profile
        fields = ["id", "user", "phone", "address", "created_at", "updated_at"]


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
        fields = "__all__"


class SellerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seller
        fields = "__all__"


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = "__all__"


class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variant
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True, read_only=True)
    class Meta:
        model = Product
        fields = "__all__"


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = "__all__"


class CartSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True, read_only=True)
    class Meta:
        model = Cart
        fields = ["id", "uuid", "user", "items", "created_at", "updated_at"]
        read_only_fields = ["uuid", "user"]


class SuborderSerializer(serializers.ModelSerializer):
    items = ItemSerializer(many=True, read_only=True)
    class Meta:
        model = Suborder
        fields = "__all__"


class OrderSerializer(serializers.ModelSerializer):
    suborders = SuborderSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = ["id", "uuid", "user", "total", "suborders", "created_at", "updated_at"]
        read_only_fields = ["uuid", "user", "total"]