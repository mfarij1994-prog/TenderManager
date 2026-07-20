from django.contrib import admin
from .models import Platform, Account, Tender, Timeline, ExchangeRate, AccountDocument

# ----- تسجيل منصة -----
@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'created_at')
    search_fields = ('name',)

# ----- تسجيل حساب -----
@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('username', 'platform', 'created_at')
    search_fields = ('username', 'platform__name')
    list_filter = ('platform',)

# ----- تسجيل مناقصة (الأهم) -----
@admin.register(Tender)
class TenderAdmin(admin.ModelAdmin):
    list_display = ('tender_number', 'issuing_entity', 'bid_value', 'currency', 'status', 'closing_date')
    search_fields = ('tender_number', 'issuing_entity')
    list_filter = ('status', 'currency', 'closing_date')
    ordering = ('-closing_date',)
    # عرض الحقول بشكل منظم في صفحة التفاصيل
    fieldsets = (
        ('معلومات أساسية', {
            'fields': ('account', 'tender_number', 'issuing_entity')
        }),
        ('المالية والعملة', {
            'fields': ('bid_value', 'currency')
        }),
        ('التوقيت والحالة', {
            'fields': ('closing_date', 'status')
        }),
        ('ملفات وملاحظات', {
            'fields': ('pdf_file', 'notes')
        }),
    )

# ----- تسجيل سجل المتابعة -----
@admin.register(Timeline)
class TimelineAdmin(admin.ModelAdmin):
    list_display = ('tender', 'note_preview', 'created_at')
    list_filter = ('created_at',)
    
    def note_preview(self, obj):
        return obj.note[:50] + '...' if len(obj.note) > 50 else obj.note
    note_preview.short_description = "ملاحظة (مختصرة)"

# ----- تسجيل أسعار الصرف -----
@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ('get_currency_display', 'rate_to_usd', 'updated_at')
    list_filter = ('currency',)

# ----- تسجيل مستندات الحساب -----
@admin.register(AccountDocument)
class AccountDocumentAdmin(admin.ModelAdmin):
    list_display = ('account', 'get_document_type_display', 'expiry_date', 'uploaded_at')
    search_fields = ('account__username',)
    list_filter = ('document_type', 'expiry_date')