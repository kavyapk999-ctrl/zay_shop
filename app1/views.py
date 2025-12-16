from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from.models import User,Category,Product,Order,OrderItem,ShippingAddress
from django.contrib.auth import logout as auth_logout
from django.core.paginator import Paginator
from decimal import Decimal


# Create your views here.
def about(request):
    if 'email_id' in request.session:
        current_user = request.session['email_id']
        cart = request.session.get('cart', {})
        cart_count = sum(item['quantity'] for item in cart.values())
        return render(request, "about.html", {
            'current_user': current_user,
            'cart_count': cart_count,})
    return render(request,'about.html')

def index(request):
    if 'email_id' in request.session:
        current_user = request.session['email_id']
        cart = request.session.get('cart', {})
        cart_count = sum(item['quantity'] for item in cart.values())
        #print(current_user)
        return render(request, "index.html", {
            'current_user': current_user,
            'cart_count': cart_count,})
    return render(request,'index.html')

def contact(request):
    if 'email_id' in request.session:
        current_user = request.session['email_id']
        cart = request.session.get('cart', {})
        cart_count = sum(item['quantity'] for item in cart.values())
        #print(current_user)
        return render(request, "contact.html", {
            'current_user': current_user,
            'cart_count': cart_count,})
    return render(request,'contact.html')


def register(request):
    if request.method=='POST':
        name= request.POST['name']
        email=request.POST['email']
        password=request.POST['password']
        phone= request.POST['phone']

        if User.objects.filter(email_id=email).exists():
            print("email exist")
            messages.error(request, "Email already registered.")
        else:
            User.objects.create(name=name, email_id=email, password=password,  phone_no=phone)
            return redirect('login')
    return render (request,'register.html')

def login(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        try:
            user = User.objects.filter(email_id=email, password=password).first()
            if user:
                request.session['email_id'] = email
                return redirect("index")
            else:
                messages.error(request, "Invalid password.")
        except User.DoesNotExist:
            messages.error(request, "User not found.")
    return render(request,'login.html')

def logout(request):
    auth_logout(request)
    return redirect('index')


def shop(request):
    current_user = request.session.get('email_id')
    cart = request.session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())

    query = request.GET.get('q')
    category_id = request.GET.get('category')
    sort = request.GET.get('sort')

    # Get all active products
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()

    if query:
        products = products.filter(name__icontains=query)

    if category_id:
        products = products.filter(category_id=category_id)

    # Sorting
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name_asc':
        products = products.order_by('name')

    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    return render(request, 'shop.html', {
        'products': products,
        'categories': categories,
        'current_user': current_user,
        'cart_count': cart_count,
    })


def product_detail(request, pk):
    product = Product.objects.get(pk=pk)
    return render(request, 'product_detail.html', {'product': product})


def cart(request):
    cart = request.session.get('cart', {})
    cart_items = []

    total = 0

    for pid, item in cart.items():
        subtotal = item['price'] * item['quantity']
        total += subtotal

        cart_items.append({
            'id': pid,
            'name': item['name'],
            'price': item['price'],
            'quantity': item['quantity'],
            'image': item.get('image', ''),
            'subtotal': subtotal,
        })

    current_user = request.session.get('email_id')
    cart_count = sum(item['quantity'] for item in cart.values())

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total,
        'current_user': current_user,
        'cart_count': cart_count,
    })



def add_to_cart(request, product_id):
    if 'email_id' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')
    current_user = request.session.get('email_id')
    try:

        product = Product.objects.get(id=product_id, is_active=True)
    except Product.DoesNotExist:
        messages.error(request, "Product not found.")
        return redirect('shop')

    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
            'image': product.image.url if product.image else '',
        }
    request.session['cart'] = cart
    request.session.modified = True

    messages.success(request, f"{product.name} added to cart!")
    return redirect('cart')

def add_cart_item(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id]['quantity'] += 1
    else:
        product = Product.objects.get(id=product_id)
        cart[product_id] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1
        }

    request.session['cart'] = cart
    return redirect('cart')
def remove_cart_item(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    if product_id in cart:
        if cart[product_id]['quantity'] > 1:
            cart[product_id]['quantity'] -= 1
        else:
            del cart[product_id]

    request.session['cart'] = cart
    return redirect('cart')

def remove_from_cart(request, product_id):
    if 'email_id' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if pid in cart:
        del cart[pid]
        request.session['cart'] = cart
        messages.success(request, "Product removed from cart.")
    else:
        messages.warning(request, "Item not found in cart.")
    return redirect('cart')

def checkout(request):
    if 'email_id' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')

    current_user = request.session.get('email_id')
    cart = request.session.get('cart', {})

    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect('shop')

    products = []
    total = Decimal('0.00')

    for pid, item in cart.items():
        product = Product.objects.get(pk=pid)
        subtotal = Decimal(item['price']) * item['quantity']
        total += subtotal
        products.append({
            'product': product,
            'quantity': item['quantity'],
            'subtotal': subtotal
        })

    if request.method == 'POST':
        user = User.objects.get(email_id=request.session['email_id'])

    
        order = Order.objects.create(
            user=user,
            total_price=total,
            is_paid=False   
        )

    
        for item in products:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].price
            )

        ShippingAddress.objects.create(
            user=user,
            order=order,
            address=request.POST['address'],
            city=request.POST['city'],
            postal_code=request.POST['postal_code'],
            country=request.POST['country']
        )
        return redirect('payment', order_id=order.id)

    return render(request, 'checkout.html', {
        'cart_items': products,
        'total': total,
        'current_user': current_user,
    })


def order_success(request, order_id):
    if 'email_id' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')

    current_user = request.session['email_id']
    order = get_object_or_404(Order, id=order_id)

    return render(request, 'order_success.html', {
        'current_user': current_user,
        'order': order,
    })

def order_history(request):
    if 'email_id' not in request.session:
        messages.error(request, "Please log in first.")
        return redirect('login')
    current_user = request.session.get('email_id')
    cart = request.session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())

    email = request.session['email_id']

    try:
        user = User.objects.get(email_id=email)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('login')

    orders = Order.objects.filter(user=user).order_by('-created_at')

    return render(request, 'order_history.html', {'orders': orders,'current_user': current_user,'cart_count': cart_count,})


def payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        order.is_paid = True
        order.save()
        request.session['cart'] = {}

        return redirect("payment_success", order_id=order.id)

    return render(request, "payment.html", {"order": order})

def payment_success(request, order_id):
    order = Order.objects.get(id=order_id)
    return render(request, "payment_success.html", {"order": order})



