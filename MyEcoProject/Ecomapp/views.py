from .models import HomeBanner, Category, Product, Profile, CartItem, Order, OrderItem, Wishlist
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout as auth_logout
from django.db.models import Q
# Create your views here.

import os
from django.conf import settings
import base64

def home(request):
    # Active abnners ko nikalna
    banners = HomeBanner.objects.filter(active=True)
    # Featured products aur categories bhi le lete hai
    categories = Category.objects.all()
    featured_products = Product.objects.filter(is_featured=True)

    context = {
        'banners' : banners,
        'categories' : categories,
        'products' : featured_products,
    }
    return render(request, 'home.html', context)

def shop(request):
    category_slug = request.GET.get('category') # URL se ex.'shoes' uthayega

    categories = Category.objects.all()

    if category_slug and category_slug != None:
        # Sirf wahi products lao jinki category ka slug match kare
        products = Product.objects.filter(category__slug=category_slug)
    else:
        # Agar URL mein kuch nahi hai, toh saare products dikhao
        products = Product.objects.all()

    context = {
        'products' : products,
        'categories' : categories, # Isse sidbar mein real categories dikhengi
    }

    return render(request, 'shop.html', context)

def about(request):
    items_count = Product.objects.count()

    brands_count = Category.objects.count()

    context = {
        'items_sold' : items_count,
        'brands_count' : brands_count,
    }
    return render(request, 'about.html', context)

def categories(request):
    all_cats = Category.objects.all()
    return render(request, 'categories.html', {'categories':all_cats})

def product_detail(request, slug):
    # Slug ke basis par product dhoondna, agar nahi mila toh 404 error
    product = get_object_or_404(Product, slug=slug)

    # Related_product (Usi category ke dusre products)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    context = {
        'product' : product,
        'related_products' :related_products
    }
    return render(request, 'product_details.html', context)

# -- Login View --
def login_view(request):
    if request.method == "POST":
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'login.html')

# -- Signup View --
def signup(request):
    if request.method == "POST":
        n = request.POST.get('name') # full name
        e = request.POST.get('email')
        p = request.POST.get('password')
        cp = request.POST.get('c_password')
        if p != cp:
            messages.error(request, "Passwords do not match!")
            return redirect('signup')
        
        # Naya user banana (Username ke taur par email use kar rahe hain)
        user = User.objects.create_user(username=e, email=e, password=p)
        user.first_name = n
        user.save()

        # Magic line: user bante hi uski profile bhi bana do
        Profile.objects.create(user=user)

        messages.success(request, "Account and Profile created! Please login.")
        return redirect('login')
    return render(request, 'signup.html')

# -- Forget Password View (basic) --
def forget_password(request):
    if request.method == "POST":
        email = request.POST.get(email)
        # Yaha email verify karna ka logic aata hai
        messages.info(request, f"Recovery link sent to {email} (if registerd).")
    return render(request, 'forget_password.html')

# -- Logout View --
def logout(request):
    auth_logout(request)
    return redirect('login')


@login_required
def profile_update(request):
    if request.method == "POST":
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.address = request.POST.get('address')
        request.user.save()

        profile = request.user.profile
        # Data fetch karna
        profile.bio = request.POST.get('bio')
        if request.FILES.get('profile_pic'):
            profile.profile_pic = request.FILES.get('profile_pic')
        profile.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('dashboard')
    
    return render(request, 'profile_update.html')

@login_required
def dashboard(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'dashboard.html', {'orders':orders})

def cart_view(request):
    if not request.user.is_authenticated:
        return redirect('login') # Bina login ka cart nahi milega
    
    items = CartItem.objects.filter(user=request.user)
    total = sum(item.total_price() for item in items)

    return render(request, 'cart.html', {
        'items' : items,
        'total' : total
    })

def cart_context(request):
    count = 0
    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
        for item in items:
            count += item.quantity
    return {'cart_count':count}

def add_to_cart(request, product_id):
    if not request.user.is_authenticated:
        return redirect('login')
    
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    if created:
        messages.success(request, f'{product.name} added to cart!')
    else:
        messages.info(request, f'Increased quantity for {product.name}.')
    
    return redirect(request.META.get('HTTP_REFERER', 'shop'))

def remove_from_cart(request, item_id):
    if not request.user.is_authenticated:
        return redirect('login')

    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)
    cart_item.delete()
    return redirect('cart_view')

def update_cart(request, item_id, action):
    cart_item = get_object_or_404(CartItem, id=item_id, user=request.user)

    if action == 'increment':
        cart_item.quantity += 1
    elif action == 'decrement' and cart_item.quantity > 1:
        cart_item.quantity -= 1

    cart_item.save()
    return redirect('cart_view')

def checkout_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('shop')
    
    total = sum(item.total_price() for item in cart_items)
    
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')

        order = Order.objects.create(
            user = request.user,
            full_name = full_name,
            phone = phone,
            address = address,
            city = city,
            pincode = pincode,
            total_amount = total
        )

        for item in cart_items:
            OrderItem.objects.create(
                order = order,
                product = item.product,
                price = item.product.price,
                quantity = item.quantity
            )

        return redirect('payment_view', order_id=order.id)
    
    return render(request, 'checkout.html', {
        'cart_items' : cart_items,
        'total' : total
    })

def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    user_order_no = Order.objects.filter(user=request.user, id__lte=order.created_at).count()

    return render(request, 'order_success.html', {
        'order':order,
        'user_order_no':user_order_no
    })

def payment_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == 'POST':
        order.paid = True
        order.save()
        CartItem.objects.filter(user=request.user).delete()
        return redirect('order_success', order_id=order.id)
    
    return render(request, 'payment.html', {
        'order_id':order_id,
        'total_amount':order.total_amount
    })


from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa


def link_callback(uri, rel):
    """
    Convert HTML URIs to absolute system paths so xhtml2pdf can find those files
    """
    static_url = settings.STATIC_URL
    static_root = settings.STATIC_ROOT
    media_url = settings.MEDIA_URL
    media_root = settings.MEDIA_ROOT

    if uri.startswith(media_url):
        path = os.path.join(media_root, uri.replace(media_url, ""))
    elif uri.startswith(static_url):
        path = os.path.join(static_root, uri.replace(static_url, ""))
    else:
        return uri
    
    # Make sure this file exists
    if not os.path.isfile(path):
        raise Exception('media URI must help to a valid file')
    return path

def download_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    logo_path = os.path.join(settings.BASE_DIR, 'static/img/logo.png')
    logo_base64 = ""
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as image_file:
            logo_base64 = base64.b64encode(image_file.read()).decode('utf-8')

    data = {
        'order' : order,
        'items' : order.items.all(),
        'logo_base64' :logo_base64,
    }

    template = get_template('invoice_pdf.html')
    html = template.render(data)

    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)

    if not pdf.err:
        response = HttpResponse(result.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice_{order.id}.pdf"'
        return response
    
    return HttpResponse("Error,generating pdf", status=400)

def search_view(request):
    query = request.GET.get('q')
    results = []

    if query:
        results = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(name__icontains=query) | Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

    return render(request, 'search_results.html', {'results':results, 'query':query})

def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.user.is_authenticated:
        Wishlist.objects.get_or_create(user=request.user, product=product)
    
    return redirect('wishlist_page')

def view_wishlist(request):
    
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'wishlist.html', {'wishlist_items':wishlist_items})

def remove_from_wishlist(request, item_id):
    item = get_object_or_404(Wishlist, id=item_id, user=request.user)
    item.delete()
    return redirect('wishlist_page')