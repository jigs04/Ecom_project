from django.urls import path
from .views import home, shop, about, categories
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', home, name='home'),
    path('shop/', shop, name='shop'),
    path('categories/', categories, name='categories'),
    path('about/', about, name='about'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile-update/', views.profile_update, name='profile_update'),
    path('forget_password/', views.forget_password, name='forget_password'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart_view'),
    path('remove-item/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/<int:item_id>/<str:action>', views.update_cart, name='update_cart'),
    path('checkout/', views.checkout_view, name='checkout_view'),
    path('payment/<int:order_id>/', views.payment_view, name='payment_view'),
    path('order-success/<int:order_id>/', views.order_success, name='order_success'),
    path('download-invoice/<int:order_id>/', views.download_invoice, name='download_invoice'),
    path('search/', views.search_view, name='search'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist', views.view_wishlist, name='wishlist_page'),
    path('remove-from-wishlist/<int:item_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
]