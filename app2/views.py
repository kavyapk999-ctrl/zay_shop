from django.shortcuts import render
from django.shortcuts import render, redirect, get_object_or_404
from app1.models import Product, Category  

def dashboard(request):
    if not request.session.get('admin_logged_in'):  
        return redirect('admin_login')
    products = Product.objects.all()
    return render(request, 'dashboard.html', {'products': products,})


def add_product(request):
    if not request.session.get('admin_logged_in'):  
        return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST['name']
        price = request.POST['price']
        category_id = request.POST['category']
        image = request.FILES.get('image')

        category = Category.objects.get(id=category_id)

        Product.objects.create(
            name=name,
            price=price,
            category=category,
            image=image
        )
        return redirect('dashboard')

    categories = Category.objects.all()
    return render(request, 'add_product.html', {'categories': categories})


def edit_product(request, pid):
    if not request.session.get('admin_logged_in'): 
        return redirect('admin_login')
    product = get_object_or_404(Product, id=pid)

    if request.method == 'POST':
        product.name = request.POST['name']
        product.price = request.POST['price']
        product.quantity = request.POST['quantity']
        product.category_id = request.POST['category']

        if request.FILES.get('image'):
            product.image = request.FILES['image']

        product.save()
        return redirect('dashboard')

    categories = Category.objects.all()
    return render(request, 'edit_product.html', {
        'product': product,
        'categories': categories
    })


def delete_product(request, pid):
    product = get_object_or_404(Product, id=pid)
    product.delete()
    return redirect('dashboard')

def login(request):
    admin_email='admin@gmail.com'
    admin_password='admin'
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        if admin_email==email and admin_password==password:
            request.session['admin_logged_in'] = True
            return redirect("dashboard")
        else:
            return redirect("admin_login")
    return render(request,'admin_login.html')

def admin_logout(request):
    request.session.flush()
    return redirect('admin_login')




