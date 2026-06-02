from django.db import models

class Customer(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    # kitne orders kiye
    def total_orders(self):
        return self.invoice_set.count()

    # total kitna spend kiya
    def total_spent(self):
        from django.db.models import Sum
        total = self.invoice_set.aggregate(
            t=Sum('total_amount')
        )['t']
        return total or 0