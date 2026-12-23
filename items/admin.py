from django.contrib import admin
from .models import Category, Item


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'report_type', 'category', 'colour', 'campus_zone', 'status', 'reported_by', 'created_at')
    list_filter = ('report_type', 'status', 'category', 'colour', 'campus_zone')
    search_fields = ('title', 'description', 'location')