from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'lat', 'lon', 'service_radius']
    list_filter = ['service_radius']
    search_fields = ['name']
    ordering = ['id']