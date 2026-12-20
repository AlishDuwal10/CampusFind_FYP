from django.shortcuts import render
from .models import Item


def home(request):
    recent_items = Item.objects.filter(status='open').order_by('-created_at')[:6]
    return render(request, 'home.html', {'recent_items': recent_items})