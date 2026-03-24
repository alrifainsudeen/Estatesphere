from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('listings/', views.listings, name='listings'),
    path('property/<int:pk>/', views.property_detail, name='property_detail'),

    # Property CRUD
    path('property/add/', views.add_property, name='add_property'),
    path('property/<int:pk>/edit/', views.edit_property, name='edit_property'),
    path('property/<int:pk>/delete/', views.delete_property, name='delete_property'),
    path('my-properties/', views.my_properties, name='my_properties'),

    # Enquiries & Leads
    path('my-enquiries/', views.my_enquiries, name='my_enquiries'),
    path('manage-leads/', views.manage_leads, name='manage_leads'),
    path('lead/<int:pk>/status/', views.update_lead_status, name='update_lead_status'),
    path('lead/<int:enquiry_pk>/schedule/', views.schedule_visit, name='schedule_visit'),

    # Analytics
    path('analytics/', views.analytics_dashboard, name='analytics'),

    # Admin panel
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/approve/<int:pk>/', views.approve_property, name='approve_property'),
    path('admin-panel/reject/<int:pk>/', views.reject_property, name='reject_property'),
    path('admin-panel/featured/<int:pk>/', views.toggle_featured, name='toggle_featured'),

    # Dashboard (redirect to accounts dashboard)
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
]