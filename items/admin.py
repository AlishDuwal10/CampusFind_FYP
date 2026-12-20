from django.contrib import admin
from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'category', 'status', 'reported_by', 'created_at')
    list_filter = ('report_type', 'status', 'category')
    search_fields = ('title', 'description', 'location')