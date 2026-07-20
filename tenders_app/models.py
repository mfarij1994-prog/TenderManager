from django.db import models

from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from cryptography.fernet import Fernet
import base64
import hashlib

# ----- إعداد التشفير لحماية كلمات المرور -----
def get_encryption_key():
    # نستخدم مفتاح Django السري كمفتاح تشفير (مع تعديل الطول)
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key)

def encrypt_password(password):
    f = Fernet(get_encryption_key())
    return f.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password):
    f = Fernet(get_encryption_key())
    return f.decrypt(encrypted_password.encode()).decode()

# ----- نموذج المنصة (مثل: موقع وزارة النقل) -----
class Platform(models.Model):
    name = models.CharField(max_length=200, verbose_name="اسم المنصة")
    url = models.URLField(verbose_name="رابط المنصة")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "منصة"
        verbose_name_plural = "المنصات"

# ----- نموذج الحساب الشخصي على المنصة -----
class Account(models.Model):
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE, related_name='accounts', verbose_name="المنصة")
    username = models.CharField(max_length=200, verbose_name="اسم المستخدم")
    password = models.TextField(verbose_name="كلمة المرور (مشفرة)")  # ستُخزن مشفرة
    notes = models.TextField(blank=True, verbose_name="ملاحظات إضافية")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # قبل الحفظ: إذا كانت كلمة المرور جديدة ولم تبدأ بصيغة التشفير، نقوم بتشفيرها
        if self.password and not self.password.startswith('gAAAAA'):  # بصمة تشفير Fernet
            self.password = encrypt_password(self.password)
        super().save(*args, **kwargs)

    def get_decrypted_password(self):
        """دالة لفك تشفير كلمة المرور عند الحاجة"""
        try:
            return decrypt_password(self.password)
        except:
            return "خطأ في فك التشفير"

    def __str__(self):
        return f"{self.username} - {self.platform.name}"

    class Meta:
        verbose_name = "حساب"
        verbose_name_plural = "الحسابات"

# ----- نموذج المناقصة (قلب التطبيق) -----
class Tender(models.Model):
    # حالة المناقصة (خيارات محددة)
    STATUS_CHOICES = [
        ('draft', 'مسودة (قيد التجهيز)'),
        ('submitted', 'مُرسلة (قيد المنافسة)'),
        ('won', 'فائز 🏆'),
        ('lost', 'خاسر ❌'),
    ]

    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='tenders', verbose_name="الحساب المستخدم")
    tender_number = models.CharField(max_length=100, verbose_name="رقم المناقصة")
    issuing_entity = models.CharField(max_length=250, verbose_name="جهة الطرح")
    bid_value = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name="قيمة العطاء")
    currency = models.CharField(max_length=3, choices=[('SYP', 'ليرة سورية'), ('USD', 'دولار أمريكي'), ('EUR', 'يورو'), ('TRY', 'ليرة تركية'), ('GBP', 'جنيه إسترليني')], default='SYP', verbose_name="عملة العطاء")
    closing_date = models.DateTimeField(verbose_name="موعد الإغلاق")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name="الحالة")
    pdf_file = models.FileField(upload_to='tenders_pdfs/', blank=True, null=True, verbose_name="ملف العطاء (PDF)")
    notes = models.TextField(blank=True, verbose_name="ملاحظات داخلية")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.tender_number} - {self.issuing_entity}"

    class Meta:
        verbose_name = "مناقصة"
        verbose_name_plural = "المناقصات"
        ordering = ['-closing_date']  # الأقرب للانتهاء يظهر أولاً

# ----- نموذج سجل المتابعة (التسلسل الزمني) -----
class Timeline(models.Model):
    tender = models.ForeignKey(Tender, on_delete=models.CASCADE, related_name='timelines', verbose_name="المناقصة")
    note = models.TextField(verbose_name="ملاحظة المتابعة")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"متابعة {self.tender.tender_number} - {self.created_at.strftime('%Y-%m-%d')}"

    class Meta:
        verbose_name = "سجل متابعة"
        verbose_name_plural = "سجلات المتابعة"
        ordering = ['-created_at']

# ----- نموذج العملات وأسعار الصرف -----
class ExchangeRate(models.Model):
    CURRENCY_CHOICES = [
        ('SYP', 'ليرة سورية'),
        ('USD', 'دولار أمريكي'),
        ('EUR', 'يورو'),
        ('TRY', 'ليرة تركية'),
        ('GBP', 'جنيه إسترليني'),
    ]
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, unique=True, verbose_name="العملة")
    rate_to_usd = models.DecimalField(max_digits=10, decimal_places=4, verbose_name="سعر الصرف مقابل الدولار")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخر تحديث")

    def __str__(self):
        return f"{self.get_currency_display()} (1 USD = {self.rate_to_usd})"

    class Meta:
        verbose_name = "سعر صرف"
        verbose_name_plural = "أسعار الصرف"

# ----- نموذج مستندات الحساب (للتسجيل في المنصات) -----
class AccountDocument(models.Model):
    DOCUMENT_TYPES = [
        ('commercial_record', 'سجل تجاري'),
        ('contractor_license', 'رخصة مقاول'),
        ('id_card', 'الهوية الشخصية'),
        ('tax_card', 'بطاقة ضريبية'),
        ('zakat_certificate', 'شهادة زكاة'),
        ('bank_guarantee', 'ضمان بنكي'),
        ('other', 'أخرى'),
    ]
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='documents', verbose_name="الحساب التابع")
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES, verbose_name="نوع المستند")
    file = models.FileField(upload_to='account_docs/%Y/%m/%d/', verbose_name="الملف (PDF أو صورة)")
    expiry_date = models.DateField(blank=True, null=True, verbose_name="تاريخ الانتهاء (إن وجد)")
    notes = models.TextField(blank=True, verbose_name="ملاحظات إضافية")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الرفع")

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.account.username}"

    class Meta:
        verbose_name = "مستند حساب"
        verbose_name_plural = "مستندات الحسابات"

