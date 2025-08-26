from django.db import transaction
from django.contrib.auth.models import User
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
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
from .serializers import (
UserSerializer, ProfileSerializer, SellerSerializer, ManufacturerSerializer,
CategorySerializer, SaleSerializer, ProductSerializer, VariantSerializer,
ItemSerializer, CartSerializer, OrderSerializer, SuborderSerializer
)
from .permissions import IsOwnerOrReadOnly


# ---------- Read-only catalog endpoints ----------
class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(visible=True, available=True)
    serializer_class = CategorySerializer


class SaleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Sale.objects.filter(available=True)
    serializer_class = SaleSerializer


class SellerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Seller.objects.all()
    serializer_class = SellerSerializer


class ManufacturerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.filter(visible=True, available=True).prefetch_related("variants", "categories")
    serializer_class = ProductSerializer


class VariantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Variant.objects.filter(visible=True, available=True)
    serializer_class = VariantSerializer


# ---------- User/Profile ----------
class ProfileViewSet(viewsets.ModelViewSet):
    serializer_class = ProfileSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)


# ---------- Cart ----------
class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def get_queryset(self):
        return Cart.objects.filter(user=self.request.user).prefetch_related("items")
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    @action(detail=True, methods=["post"], url_path="add-item")
    def add_item(self, request, pk=None):
        cart = self.get_object()
        variant_id = request.data.get("variant_id")
        quantity = int(request.data.get("quantity", 1))
        if not variant_id:
            return Response({"detail": "variant_id requerido"}, status=400)
        try:
            variant = Variant.objects.get(pk=variant_id, available=True, visible=True)
        except Variant.DoesNotExist:
            return Response({"detail": "Variante inexistente"}, status=404)
        product = variant.product
        price = variant.price
        item = Item.objects.create(
            variant=variant, product=product, quantity=quantity,
            price=price, price_without_taxes=variant.price_without_taxes,
            sale=variant.sale or product.sale,
        )
        cart.items.add(item)
        return Response(ItemSerializer(item).data, status=201)
    
    @action(detail=True, methods=["post"], url_path="remove-item")
    def remove_item(self, request, pk=None):
        cart = self.get_object()
        item_id = request.data.get("item_id")
        if not item_id:
            return Response({"detail": "item_id requerido"}, status=400)
        try:
            item = cart.items.get(pk=item_id)
        except Item.DoesNotExist:
            return Response({"detail": "Item no encontrado en el carrito"}, status=404)
        cart.items.remove(item)
        item.delete()
        return Response(status=204)
    
# ---------- Orders & Checkout ----------
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsOwnerOrReadOnly]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("suborders__items")
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user, total=0)

    @action(detail=False, methods=["post"], url_path="checkout")
    @transaction.atomic
    def checkout(self, request):
        """Converts the authenticated user's cart into an order with
        suborders by seller."""
        try:
            cart = Cart.objects.select_for_update().get(user=request.user)
        except Cart.DoesNotExist:
            return Response({"detail": "El usuario no tiene carrito"}, status=400)
        if cart.items.count() == 0:
            return Response({"detail": "El carrito está vacío"}, status=400)
        order = Order.objects.create(user=request.user, total=0)
        suborders_by_seller = {}
        total = 0
        for item in cart.items.select_related("variant__product__seller").all():
            seller = item.variant.product.seller
            if seller.id not in suborders_by_seller:
                suborders_by_seller[seller.id] = Suborder.objects.create(
                    seller=seller, order=order, subtotal=0
                )

            suborder = suborders_by_seller[seller.id]
            suborder.items.add(item)
            suborder.subtotal += item.price * item.quantity
            suborder.save()

# reduce stock

            if item.variant.stock < item.quantity:
                raise ValueError(f"Stock insuficiente para {item.variant.sku}")
            item.variant.stock -= item.quantity
            item.variant.save()
            total += item.price * item.quantity
        order.total = total
        order.save()

# clear cart
        cart.items.clear()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
    
class SuborderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SuborderSerializer
    permission_classes = [IsOwnerOrReadOnly]
    def get_queryset(self):
        return Suborder.objects.filter(order__user=self.request.user).prefetch_related("items")