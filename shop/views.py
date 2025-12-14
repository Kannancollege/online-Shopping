from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Category, Product, Cart, CartItem, Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .forms import SignupForm
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from shop.models import Cart, CartItem, Product, Coupon

# Home Page - Display all categories
def home(request):
    categories = Category.objects.all()
    return render(request, 'shop/home.html', {'categories': categories})

# Category Products - Display products in a specific category
def category_products(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category)
    return render(request, 'shop/category_products.html', {'category': category, 'products': products})

# Product Detail - Display details of a specific product
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'shop/product_detail.html', {'product': product})

# View to add items to the cart
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    cart_item.quantity += 1
    cart_item.save()
    return redirect('view_cart')

# View to display the cart [updated]
def view_cart(request):
    if request.method == "POST":
        action = request.POST.get("action")
        
        if action == "update_quantity":
            # Update cart item quantities
            for item_id, quantity in request.POST.items():
                if item_id.startswith("quantity_"):
                    cart_item_id = item_id.split("_")[1]
                    try:
                        cart_item = CartItem.objects.get(id=cart_item_id)
                        cart_item.quantity = int(quantity)
                        cart_item.save()
                    except (CartItem.DoesNotExist, ValueError):
                        pass
        elif action == "clear_cart":
            # Clear the cart
            if request.user.is_authenticated:
                cart, created = Cart.objects.get_or_create(user=request.user)
                CartItem.objects.filter(cart=cart).delete()
        elif action == "apply_coupon":
            # Handle coupon logic (e.g., dummy implementation)
            coupon_code = request.POST.get("coupon_code")
            if coupon_code == "DISCOUNT10":
                request.session["discount"] = 10

    # Get the cart and items
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart_items = CartItem.objects.filter(cart=cart)

        # Calculate subtotal and total price
        total_price = 0
        for item in cart_items:
            item.subtotal = item.product.price * item.quantity
            total_price += item.subtotal

        # Apply discount if available
        discount = request.session.get("discount", 0)
        grand_total = total_price - discount

        return render(
            request,
            "shop/cart.html",
            {
                "cart_items": cart_items,
                "total_price": total_price,
                "discount": discount,
                "grand_total": grand_total,
            },
        )
    else:
        return redirect("login")

# View to remove items from the cart
@login_required
def remove_from_cart(request, cart_item_id):
    cart_item = get_object_or_404(CartItem, id=cart_item_id, cart__user=request.user)
    cart_item.delete()
    return redirect('view_cart')

#Modify Items in Cart
@login_required
def update_cart_item(request, cart_item_id):
    if request.method == "POST":
        cart_item = CartItem.objects.get(id=cart_item_id, cart__user=request.user)
        new_quantity = int(request.POST.get("quantity", 1))
        if new_quantity > 0:
            cart_item.quantity = new_quantity
            cart_item.save()
        else:
            cart_item.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})

# Use Django's built-in login view for simplicity
class CustomLoginView(LoginView):
    template_name = 'shop/login.html'  # Specify the template for login page
    redirect_authenticated_user = True  # Redirect to home page if the user is already logged in

# Checkout View
@login_required
def checkout(request):
    # Retrieve or create the user's cart
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = CartItem.objects.filter(cart=cart)

    # If cart is empty, redirect to the cart page with an error message
    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('view_cart')

    if request.method == "POST":
        shipping_address = request.POST.get('shipping_address')

        if not shipping_address:
            messages.error(request, "Please provide a shipping address.")
            return redirect('checkout')

        # Calculate total price of the order
        total_price = sum(item.product.price * item.quantity for item in cart_items)

        # Create a new order
        order = Order.objects.create(
            user=request.user,
            shipping_address=shipping_address,
            total_price=total_price,
            payment_status='COD'  # Default payment status
        )

        # Add items from cart to the order
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity
            )

        # Clear the cart after creating the order
        cart_items.delete()

        # Redirect to the order confirmation page
        messages.success(request, "Order placed successfully!")
        return redirect('order_confirmation')  # Ensure 'order_confirmation' URL is defined

    # Render the checkout page for a GET request
    return render(request, 'shop/checkout.html', {'cart_items': cart_items})


#Order Confirmation
@login_required
def order_confirmation(request):
    # Fetch the most recent order for the user
    order = Order.objects.filter(user=request.user).order_by('-created_at').first()
    if not order:
        messages.error(request, "No recent order found.")
        return redirect('categories')  # Redirect to categories if no order exists
    return render(request, 'shop/order_confirmation.html', {'order': order})

#Profile 
@login_required
def profile(request):
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/profile.html', {'user_orders': user_orders})

#Home
def home(request):
    categories = Category.objects.all()
    return render(request, 'shop/home.html', {'categories': categories})

#Profile
@login_required
def profile(request):
    if request.method == "POST":
        user = request.user
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')

        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('profile')
    
    return render(request, 'shop/profile.html')

#Logout
def user_logout(request):
    logout(request)
    return redirect('login')

from django.shortcuts import render, redirect
from .forms import SignupForm

def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()  # This will create both User and Customer
            return redirect('login')  # Redirect to a login page or any other page
    else:
        form = SignupForm()
    return render(request, 'shop/signup.html', {'form': form})