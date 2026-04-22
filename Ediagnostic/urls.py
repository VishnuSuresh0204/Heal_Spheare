"""
URL configuration for Ediagnostic project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from EdiagApp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.Index),
    path('login/',views.login),
    path('client_reg/',views.client_reg),
    path('ad/',views.ad),

    path('admin_home/',views.admin_home),
    path('admin_client/',views.admin_client),
    path('admin_action/',views.admin_action),

    path('user_home/',views.user_home),


    path('profile_user/', views.profile_user),
    path('update_user/', views.update_user),

    # Pharmacy Routes
    path('doctor_register/', views.doctor_register),
    path('pharmacist_register/', views.pharmacist_register),
    path('pharmaHome/', views.pharmaHome),
    path('doctorHome/', views.doctorHome),
    path('view_medicine/', views.view_medicine),
    path('view_medicineDetails/', views.view_medicineDetails),
    path('add_to_cart/', views.add_to_cart),
    path('remove_from_cart/', views.remove_from_cart),
    path('place_order/', views.place_order),
    path('user_view_confirmed_orders/', views.user_view_confirmed_orders),
    path('user_view_bought_history/', views.user_view_bought_history),
    path('payment_medicine/', views.payment_medicine),
    path('add_feedback/', views.add_feedback),
    path('chat/', views.chat),

    # Pharmacist Details
    path('pharmaProfile/', views.pharmaProfile),
    path('update_pharmaProfile/', views.update_pharmaProfile),
    path('addmedicine/', views.addmedicine),
    path('view_medicine_pharma/', views.view_medicine_pharma),
    path('update_medicine/', views.update_medicine),
    path('delete_med/', views.delete_med),
    path('sales_Medicine/', views.sales_Medicine),
    path('pharmacist_view_orders/', views.pharmacist_view_orders),
    path('pharmacist_view_prescriptions/', views.pharmacist_view_prescriptions),
    path('pharmacist_fulfill_presc/', views.pharmacist_fulfill_presc),

    # Doctor Details
    path('doctorProfile/', views.doctorProfile),
    path('update_doctorProfile/', views.update_doctorProfile),
    path('doc_view_bookings/', views.doc_view_bookings),
    path('accept_doc_booking/', views.accept_doc_booking),
    path('decline_doc_booking/', views.decline_doc_booking),
    path('doc_view_prescription/', views.doc_view_prescription),
    path('prescription_patient/', views.prescription_patient),
    path('dr_viewMedicine/', views.dr_viewMedicine, name='dr_viewMedicine'),
    path('dr_viewMedicinedetails/', views.dr_viewMedicinedetails),

    # User Pharmacy Views
    path('user_view_doctors/', views.user_view_doctors),
    path('user_book_doctor/', views.user_book_doctor),
    path('user_view_appointments/', views.user_view_appointments),
    path('user_view_prescriptions/', views.user_view_prescriptions),
    path('user_view_prescription_detail/<int:id>/', views.user_view_prescription_detail, name='view_prescription_detail'),
    path('user_view_bought_history/', views.user_view_bought_history),
    path('user_invoice/', views.user_invoice),
    path('invoice_detail/<int:id>/', views.invoice_detail, name='invoice_detail'),

    # Admin Pharmacy management
    path('admin_view_doctors/', views.admin_view_doctors),
    path('admin_view_phar/', views.admin_view_phar),
    path('approve_doctor/', views.approve_doctor),
    path('reject_doctor/', views.reject_doctor),
    path('accept_pharma/', views.accept_pharma),
    path('reject_pharma/', views.reject_pharma),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
