from rest_framework.routers import DefaultRouter
from .views import (
CategoryViewSet, 
SaleViewSet, 
SellerViewSet, 
ManufacturerViewSet,
ProductViewSet, 
VariantViewSet, 
ProfileViewSet, 
CartViewSet,
OrderViewSet, 
SuborderViewSet,
)

api_router = DefaultRouter()

# catálogo (público de solo lectura)
api_router.register(r"categories", CategoryViewSet, basename="category")
api_router.register(r"sales", SaleViewSet, basename="sale")
api_router.register(r"sellers", SellerViewSet, basename="seller")
api_router.register(r"manufacturers", ManufacturerViewSet, basename="manufacturer")
api_router.register(r"products", ProductViewSet, basename="product")
api_router.register(r"variants", VariantViewSet, basename="variant")

# usuario / compra
api_router.register(r"profile", ProfileViewSet, basename="profile")
api_router.register(r"cart", CartViewSet, basename="cart")
api_router.register(r"orders", OrderViewSet, basename="order")
api_router.register(r"suborders", SuborderViewSet, basename="suborder")
