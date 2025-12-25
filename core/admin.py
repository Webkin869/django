from django.contrib import admin
from .models import Enquiry, ServiceImage

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'created_at', 'resolved')
    list_filter = ('resolved', 'created_at')
    search_fields = ('name', 'email', 'message')
    actions = ['mark_resolved', 'mark_unresolved']

    def mark_resolved(self, request, queryset):
        updated = queryset.update(resolved=True)
        self.message_user(request, f"{updated} enquiry(ies) marked as resolved.")
    mark_resolved.short_description = "Mark selected as resolved"

    def mark_unresolved(self, request, queryset):
        updated = queryset.update(resolved=False)
        self.message_user(request, f"{updated} enquiry(ies) marked as open.")
    mark_unresolved.short_description = "Mark selected as open"


@admin.register(ServiceImage)
class ServiceImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'label', 'created_at')
    search_fields = ('label',)
