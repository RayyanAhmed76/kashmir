from django.contrib import admin

from .models import EventUser, Scan


@admin.register(EventUser)
class EventUserAdmin(admin.ModelAdmin):
    list_display = ('barcode_id', 'name', 'user_type')
    search_fields = ('barcode_id', 'name')


@admin.register(Scan)
class ScanAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'barcode_id', 'scan_type', 'scanned_at')
    list_filter = ('scan_type', 'scanned_at')
    search_fields = ('barcode_id', 'user__name')
