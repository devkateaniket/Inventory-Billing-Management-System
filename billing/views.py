from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from .models import Invoice, InvoiceItem
from .forms import InvoiceForm, InvoiceItemForm
from inventory.models import Product, StockTransaction
from django.http import HttpResponse
from django.template.loader import render_to_string


# --- auto generate invoice number ---
@login_required
def generate_invoice_number():
    today = timezone.now().strftime('%Y%m%d')
    last = Invoice.objects.filter(
        invoice_number__startswith=f'INV-{today}'
    ).count()
    return f'INV-{today}-{last + 1:03d}'

# --- Invoice List ---
@login_required
def invoice_list(request):
    invoices = Invoice.objects.select_related('customer').order_by('-created_at')
    return render(request, 'billings/invoice_list.html', {'invoices': invoices})

# --- Create Invoice ---
@login_required
def invoice_create(request):
    form = InvoiceForm(request.POST or None)
    item_form = InvoiceItemForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.invoice_number = generate_invoice_number()
            invoice.save()

            # process each item submitted
            products = request.POST.getlist('product')
            quantities = request.POST.getlist('quantity')

            for product_id, qty in zip(products, quantities):
                if product_id and qty:
                    product = Product.objects.get(pk=product_id)
                    qty = int(qty)

                    if product.stock_quantity < qty:
                        messages.error(request, f'Not enough stock for {product.name}!')
                        invoice.delete()
                        return redirect('invoice_create')

                    InvoiceItem.objects.create(
                        invoice=invoice,
                        product=product,
                        quantity=qty,
                        unit_price=product.price,
                        total_price=product.price * qty
                    )

                    # reduce stock
                    product.stock_quantity -= qty
                    product.save()

                    # log stock transaction
                    StockTransaction.objects.create(
                        product=product,
                        transaction_type='OUT',
                        quantity=qty,
                        note=f'Sold via invoice {invoice.invoice_number}'
                    )

            # calculate totals
            invoice.calculate_totals()
            messages.success(request, f'Invoice {invoice.invoice_number} created!')
            return redirect('invoice_detail', pk=invoice.pk)

    products = Product.objects.filter(stock_quantity__gt=0)
    return render(request, 'billings/invoice_created.html', {
        'form': form,
        'products': products,
    })

# --- Invoice Detail ---
@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.invoiceitem_set.select_related('product').all()
    return render(request, 'billings/invoice_details.html', {
        'invoice': invoice,
        'items': items,
    })


# --- Download Invoice PDF ---
@login_required
def invoice_pdf(request, pk):
    from weasyprint import HTML
    
    invoice = get_object_or_404(Invoice, pk=pk)
    items = invoice.invoiceitem_set.select_related('product').all()

    # render HTML template to string
    html_string = render_to_string('billings/invoice_pdf.html', {
        'invoice': invoice,
        'items': items,
    })

    # convert HTML to PDF using WeasyPrint
    html = HTML(string=html_string)
    pdf_file = html.write_pdf()

    # return as downloadable response
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
    )
    return response