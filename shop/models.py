# shop/models.py
from django.db import models
from django.contrib.auth.models import User
import uuid


# ======================
# BaseModel con timestamps
# ======================
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# ======================
# Perfil de usuario
# ======================
class Profile(BaseModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username


# ======================
# Marketplace (Vendedores y Fabricantes)
# ======================
class Seller(BaseModel):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)

    def __str__(self):
        return self.name


class Manufacturer(BaseModel):
    name = models.CharField(max_length=255)
    country = models.CharField(max_length=100, null=True, blank=True)
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="manufacturers")

    def __str__(self):
        return self.name


# ======================
# Catálogo
# ======================
class Category(BaseModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    visible = models.BooleanField(default=True)
    available = models.BooleanField(default=True)
    ancestry = models.CharField(max_length=255, blank=True, null=True)
    path = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Sale(BaseModel):
    start_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    quantity = models.PositiveIntegerField()
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"Sale {self.id} ({self.start_at} - {self.ends_at})"


class Product(BaseModel):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_without_taxes = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    origin = models.CharField(max_length=255)
    visible = models.BooleanField(default=True)
    available = models.BooleanField(default=True)
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, related_name="products")
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="products")
    categories = models.ManyToManyField(Category, related_name="products")
    sale = models.ForeignKey(Sale, null=True, blank=True, on_delete=models.SET_NULL, related_name="products")

    def __str__(self):
        return self.name


class Variant(BaseModel):
    sku = models.CharField(max_length=100, unique=True)
    ean_code = models.CharField(max_length=100, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_without_taxes = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    available = models.BooleanField(default=True)
    visible = models.BooleanField(default=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    sale = models.ForeignKey(Sale, null=True, blank=True, on_delete=models.SET_NULL, related_name="variants")

    def __str__(self):
        return f"{self.product.name} - {self.sku}"


# ======================
# Items y Carrito
# ======================
class Item(BaseModel):
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="items")
    sale = models.ForeignKey(Sale, null=True, blank=True, on_delete=models.SET_NULL, related_name="items")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_without_taxes = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"


class Cart(BaseModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")
    items = models.ManyToManyField(Item, blank=True, related_name="carts")

    def __str__(self):
        return f"Cart {self.uuid} for {self.user.username}"


# ======================
# Órdenes
# ======================
class Order(BaseModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Order {self.uuid} - {self.user.username}"


class Suborder(BaseModel):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="suborders")
    items = models.ManyToManyField(Item, related_name="suborders")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    order = models.ForeignKey(Order, related_name="suborders", on_delete=models.CASCADE)

    def __str__(self):
        return f"Suborder {self.id} - {self.seller.name}"
