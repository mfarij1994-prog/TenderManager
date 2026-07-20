from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tender/<int:tender_id>/', views.tender_detail, name='tender_detail'),
]