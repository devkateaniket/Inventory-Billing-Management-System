from django.contrib import admin
from django.urls import path, include
from reports.views import dashboard
from django.contrib.auth import views as auth_views  # ← Django ka built-in login


urlpatterns = [
    path('', dashboard, name='home'),
    path('admin/', admin.site.urls),
    path('inventory/', include('inventory.urls')),
    path('customer/', include('customer.urls')),
    path('billing/', include('billing.urls')),
    path('reports/', include('reports.urls')),
    



    # Login / Logout URLs — Django khud handle karta hai!
    path('login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'  # humara custom template
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

]