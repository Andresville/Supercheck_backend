from django.contrib import admin
from .models import (
Profile, Seller, Manufacturer, Category, Sale,
Product, Variant, Item, Cart, Order, Suborder
)

models = [Profile, Seller, Manufacturer, Category, Sale, Product, Variant,
Item, Cart, Order, Suborder]
for m in models:
    admin.site.register(m)
