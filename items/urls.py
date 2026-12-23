from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('report/', views.report_item, name='report_item'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
]