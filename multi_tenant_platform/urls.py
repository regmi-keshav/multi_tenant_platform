from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/invitations/', include('invitation_system.urls')), 
    path('api/auth/', include('auth_services.urls')),
    path('api/circuit-breaker/', include('services_circuit_breaker.urls')),  
]