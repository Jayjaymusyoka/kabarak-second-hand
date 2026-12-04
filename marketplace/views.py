from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Product, Category, Message, CustomUser
from .forms import CustomUserCreationForm, ProductForm

def home(request):
    products = Product.objects.filter(is_sold=False).order_by('-created_at')
    categories = Category.objects.all()
    
    query = request.GET.get('q')
    category_id = request.GET.get('category')
    
    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category_id:
        products = products.filter(category_id=category_id)

    return render(request, 'marketplace/home.html', {
        'products': products, 'categories': categories, 
        'search_query': query, 'selected_category': category_id
    })

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'marketplace/register.html', {'form': form})

@login_required
def sell_item(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect('home')
    else:
        form = ProductForm()
    return render(request, 'marketplace/sell_item.html', {'form': form})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'marketplace/product_detail.html', {'product': product})

@login_required
def my_listings(request):
    my_products = Product.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'marketplace/my_listings.html', {'products': my_products})

@login_required
def mark_as_sold(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.seller == request.user:
        product.is_sold = True
        product.save()
    return redirect('my_listings')

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.seller == request.user:
        product.delete()
    return redirect('my_listings')

@login_required
def chat_room(request, product_id, user_id):
    product = get_object_or_404(Product, pk=product_id)
    other_user = get_object_or_404(CustomUser, pk=user_id)
    
    if request.user == other_user:
        return redirect('home')

    messages = Message.objects.filter(product=product).filter(
        Q(sender=request.user, receiver=other_user) | Q(sender=other_user, receiver=request.user)
    ).order_by('timestamp')

    messages.filter(receiver=request.user, is_read=False).update(is_read=True)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, receiver=other_user, product=product, content=content)
            return redirect('chat_room', product_id=product.id, user_id=other_user.id)

    return render(request, 'marketplace/chat_room.html', {'product': product, 'other_user': other_user, 'messages': messages})

@login_required
def inbox(request):
    all_messages = Message.objects.filter(Q(sender=request.user) | Q(receiver=request.user)).order_by('-timestamp')
    conversations = {}
    for msg in all_messages:
        other_user = msg.receiver if msg.sender == request.user else msg.sender
        key = (msg.product.id, other_user.id)
        if key not in conversations:
            conversations[key] = {'product': msg.product, 'other_user': other_user, 'last_message': msg, 'unread_count': 0}
        if msg.receiver == request.user and not msg.is_read:
            conversations[key]['unread_count'] += 1
    return render(request, 'marketplace/inbox.html', {'conversations': conversations.values()})