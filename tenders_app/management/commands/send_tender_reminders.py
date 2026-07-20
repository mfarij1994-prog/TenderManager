from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone
from tenders_app.models import Tender
from datetime import timedelta

class Command(BaseCommand):
    help = 'إرسال تنبيهات للمناقصات التي ستنتهي خلال يومين'

    def handle(self, *args, **kwargs):
        now = timezone.now()
        # الفترة: من الآن حتى بعد يومين
        two_days_later = now + timedelta(days=2)
        
        # جلب المناقصات التي تنتهي خلال يومين ولم يتم إرسال تنبيه لها
        tenders = Tender.objects.filter(
            closing_date__gte=now,
            closing_date__lte=two_days_later,
            status__in=['draft', 'submitted']
        )
        
        count = 0
        for tender in tenders:
            # إرسال بريد إلكتروني
            try:
                send_mail(
                    subject=f'⏰ تنبيه: مناقصة {tender.tender_number} تنتهي قريباً',
                    message=f'''
                    مرحباً،

                    هذه تذكير بأن المناقصة التالية تنتهي خلال يومين:
                    - الرقم: {tender.tender_number}
                    - الجهة: {tender.issuing_entity}
                    - القيمة: {tender.bid_value} {tender.get_currency_display()}
                    - تاريخ الإغلاق: {tender.closing_date.strftime('%Y-%m-%d %H:%M')}

                    رابط المنصة: {tender.account.platform.url}
                    رابط التفاصيل: http://127.0.0.1:8000/tender/{tender.id}/

                    بالتوفيق!
                    ''',
                    from_email=None,  # سيستخدم DEFAULT_FROM_EMAIL
                    recipient_list=['your_email@gmail.com'],  # ضع بريدك هنا
                    fail_silently=False,
                )
                count += 1
                self.stdout.write(f'✅ تم إرسال تذكير للمناقصة: {tender.tender_number}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'❌ فشل إرسال تذكير للمناقصة {tender.tender_number}: {e}'))
        
        self.stdout.write(self.style.SUCCESS(f'تم إرسال {count} تذكير بنجاح.'))