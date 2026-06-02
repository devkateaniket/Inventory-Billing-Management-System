from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from customer.models import Customer
from customer.forms import CustomerForm
from billing.models import Invoice

# ----------------------------------------
# Customer List — saare customers dikhao
# ----------------------------------------
@login_required
def customer_list(request):
    query = request.GET.get('q', '')
    customers = Customer.objects.all().order_by('name')

    # search filter
    if query:
        customers = customers.filter(name__icontains=query)

    return render(request, 'customer/customer_list.html', {
        'customers': customers,
        'query': query
    })

# ----------------------------------------
# Customer Add — naya customer banao
# ----------------------------------------
@login_required
def customer_add(request):
    form = CustomerForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, '✅ Customer add ho gaya!')
        return redirect('customer_list')
    return render(request, 'customer/customer_form.html', {
        'form': form,
        'title': 'Naya Customer Add Karo'
    })

# ----------------------------------------
# Customer Edit — existing customer update
# ----------------------------------------
@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if form.is_valid():
        form.save()
        messages.success(request, '✅ Customer update ho gaya!')
        return redirect('customer_list')
    return render(request, 'customer/customer_form.html', {
        'form': form,
        'title': 'Customer Edit Karo'
    })

# ----------------------------------------
# Customer Delete — customer hatao
# ----------------------------------------
@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, '🗑️ Customer delete ho gaya!')
        return redirect('customer_list')
    return render(request, 'customer/customer_confirm_delete.html', {
        'customer': customer
    })

# ----------------------------------------
# Customer Detail — purchase history dekho
# ----------------------------------------
@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)

    # us customer ke saare invoices
    invoices = Invoice.objects.filter(
        customer=customer
    ).order_by('-created_at')

    # total amount spend kiya
    total_spent = invoices.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    # total orders count
    total_orders = invoices.count()

    # paid vs unpaid
    paid_count = invoices.filter(payment_status='PAID').count()
    unpaid_count = invoices.filter(payment_status='UNPAID').count()

    return render(request, 'customer/customer_detail.html', {
        'customer': customer,
        'invoices': invoices,
        'total_spent': total_spent,
        'total_orders': total_orders,
        'paid_count': paid_count,
        'unpaid_count': unpaid_count,
    })