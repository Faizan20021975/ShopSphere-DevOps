from django.contrib import admin
from .models import Address, CartItem, Order, OrderItem
admin.site.register([Address, CartItem, Order, OrderItem])
