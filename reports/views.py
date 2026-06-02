from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone
from django.db.models import Sum, Count, F
from datetime import timedelta
from billing.models import Invoice, InvoiceItem
from inventory.models import Product

@login_required
def dashboard(request):
    today = timezone.now().date()

    # --- Today's stats ---
    today_invoices = Invoice.objects.filter(created_at__date=today)

    today_sales = today_invoices.aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    today_invoice_count = today_invoices.count()

    # profit = sum of (unit_price - cost_price) * quantity for today
    today_profit = InvoiceItem.objects.filter(
        invoice__created_at__date=today
    ).aggregate(
        profit=Sum(
            (F('unit_price') - F('product__cost_price')) * F('quantity')
        )
    )['profit'] or 0

    # --- Low stock products ---
    low_stock_products = Product.objects.filter(
        stock_quantity__lte=F('low_stock_threshold')
    )[:5]

    # --- Weekly sales (last 7 days) ---
    weekly_labels = []
    weekly_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        label = day.strftime('%d %b')
        total = Invoice.objects.filter(
            created_at__date=day
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        weekly_labels.append(label)
        weekly_data.append(float(total))

    # --- Top 5 products by quantity sold ---
    top_products = InvoiceItem.objects.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]

    # --- Recent invoices ---
    recent_invoices = Invoice.objects.select_related(
        'customer'
    ).order_by('-created_at')[:5]

    return render(request, 'reports/dashboard.html', {
        'today_sales': today_sales,
        'today_profit': today_profit,
        'today_invoice_count': today_invoice_count,
        'low_stock_products': low_stock_products,
        'weekly_labels': weekly_labels,
        'weekly_data': weekly_data,
        'top_products': top_products,
        'recent_invoices': recent_invoices,
    })