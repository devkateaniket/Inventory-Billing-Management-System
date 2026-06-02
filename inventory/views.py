from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Product, StockTransaction
from .forms import ProductForm, StockAdjustForm
from django.db import models

# --- Product List ---
@login_required 
def product_list(request):
    query = request.GET.get('q', '')
    products = Product.objects.select_related('category').all()
    if query:
        products = products.filter(name__icontains=query)
    return render(request, 'inventory/product_list.html', {
        'products': products,
        'query': query
    })

# --- Add Product ---
@login_required
def product_add(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Product added successfully!')
        return redirect('product_list')
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Add Product'})

# --- Edit Product ---
@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, 'Product updated!')
        return redirect('product_list')
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Edit Product'})

# --- Delete Product ---
@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted!')
        return redirect('product_list')
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})

# --- Stock Adjustment ---
@login_required
def stock_adjust(request):
    form = StockAdjustForm(request.POST or None)
    if form.is_valid():
        transaction = form.save(commit=False)
        product = transaction.product
        if transaction.transaction_type == 'IN':
            product.stock_quantity += transaction.quantity
        elif transaction.transaction_type == 'OUT':
            if product.stock_quantity < transaction.quantity:
                messages.error(request, 'Not enough stock!')
                return render(request, 'inventory/stock_adjust.html', {'form': form})
            product.stock_quantity -= transaction.quantity
        elif transaction.transaction_type == 'ADJUSTMENT':
            product.stock_quantity = transaction.quantity
        product.save()
        transaction.save()
        messages.success(request, f'Stock updated for {product.name}!')
        return redirect('product_list')
    return render(request, 'inventory/stock_adjust.html', {'form': form})

# --- Low Stock Alert ---
@login_required
def low_stock(request):
    products = Product.objects.filter(
        stock_quantity__lte=models.F('low_stock_threshold')
    )
    return render(request, 'inventory/low_stock.html', {'products': products})