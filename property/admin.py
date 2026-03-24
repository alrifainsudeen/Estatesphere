from django.contrib import admin
from django.utils.html import format_html
from .models import Property, PropertyImage, Enquiry, VisitSchedule


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" height="60" style="border-radius:4px;"/>', obj.image.url)
        return '—'
    image_preview.short_description = 'Preview'


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'city', 'property_type', 'listing_type',
                    'price', 'status', 'is_featured', 'view_count', 'created_at']
    list_filter = ['status', 'property_type', 'listing_type', 'is_featured', 'is_verified', 'city']
    search_fields = ['title', 'city', 'address', 'owner__username']
    list_editable = ['status', 'is_featured']
    readonly_fields = ['view_count', 'created_at', 'updated_at']
    inlines = [PropertyImageInline]
    actions = ['approve_selected', 'reject_selected', 'mark_featured']

    def approve_selected(self, request, queryset):
        queryset.update(status='approved', is_verified=True)
        self.message_user(request, f'{queryset.count()} properties approved.')
    approve_selected.short_description = '✅ Approve selected properties'

    def reject_selected(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'{queryset.count()} properties rejected.')
    reject_selected.short_description = '❌ Reject selected properties'

    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)
        self.message_user(request, f'{queryset.count()} properties marked as featured.')
    mark_featured.short_description = '⭐ Mark as featured'


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'property', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'email', 'property__title']
    list_editable = ['status']


@admin.register(VisitSchedule)
class VisitScheduleAdmin(admin.ModelAdmin):
    list_display = ['enquiry', 'visit_date', 'visit_time', 'confirmed']
    list_editable = ['confirmed']
    list_filter = ['confirmed', 'visit_date']
