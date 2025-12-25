from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('contact/submit/', views.contact_submit, name='contact_submit'),
    # admin UI
    path('admin-panel/', views.admin_panel, name='admin_panel'),

    # admin API endpoints (staff only)
    path('api/enquiries/', views.api_enquiries, name='api_enquiries'),
    path('api/enquiries/csv/', views.api_enquiries_csv, name='api_enquiries_csv'),
    path('api/enquiries/clear-resolved/', views.api_clear_resolved, name='api_clear_resolved'),
    path('api/enquiries/<int:pk>/resolve/', views.api_enquiry_resolve, name='api_enquiry_resolve'),
    path('api/enquiries/<int:pk>/', views.api_enquiry_delete, name='api_enquiry_delete'),

    path('api/services/', views.api_services, name='api_services'),
]
