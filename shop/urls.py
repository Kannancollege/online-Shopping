from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from .views import CustomLoginView
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LoginView
from django.views.generic.base import RedirectView

urlpatterns = [

    # Redirect root URL ('/') to the login page
    path('', RedirectView.as_view(url='/login/', permanent=False), name='index'),

    # Login page
    path('login/', LoginView.as_view(template_name='shop/login.html'), name='login'),
    path('accounts/login/', CustomLoginView.as_view(), name='login'),

    # Home page
    path('home/', views.home, name='home'),

    # Category and product views
    path('category/<int:category_id>/', views.category_products, name='category_products'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),

    # Cart views
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:cart_item_id>/', views.remove_from_cart, name='remove_from_cart'),

    #Checkout View
    path('checkout/', views.checkout, name='checkout'),

    #Post-Order View
    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),

    #profile view
    path('profile/',views.profile, name='profile'),

    # Cart-related URLs
    path('update-cart-item/<int:cart_item_id>/', views.update_cart_item, name='update_cart_item'),

    #logout
    path('logout/', views.user_logout, name='logout'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    #signup
    path('signup/', views.signup, name='signup'),

] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
