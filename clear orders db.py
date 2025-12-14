from shop.models import Order

# Delete all orders
Order.objects.all().delete()
