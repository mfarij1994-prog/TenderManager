import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from tenders_app.models import ExchangeRate
from decimal import Decimal

class Command(BaseCommand):
    help = 'تحديث سعر صرف الليرة السورية من موقع الليرة اليوم'

    def handle(self, *args, **kwargs):
        try:
            # 1. جلب الصفحة
            url = 'https://sp-today.com/'
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            # 2. استخراج السعر (نبحث عن النص الذي يحتوي على السعر)
            # ملاحظة: هذا الموقع يتغير هيكله أحياناً، قد تحتاج لتعديل هذه الخوارزمية مستقبلاً.
            page_text = soup.get_text()
            # نبحث عن جزء "الليرة السورية (جديدة)= 1,XXX,XXX ليرة قديمة"
            import re
            match = re.search(r'الليرة السورية \(جديدة\)=\s*([\d,]+)', page_text)
            if match:
                # استخراج الرقم وإزالة الفواصل
                rate_str = match.group(1).replace(',', '')
                rate = Decimal(rate_str)
                
                # 3. تحديث قاعدة البيانات
                exchange_rate, created = ExchangeRate.objects.get_or_create(currency='SYP')
                exchange_rate.rate_to_usd = rate
                exchange_rate.save()
                
                self.stdout.write(self.style.SUCCESS(f'✅ تم تحديث سعر الليرة: 1 دولار = {rate} ليرة'))
            else:
                self.stdout.write(self.style.ERROR('❌ لم يتم العثور على السعر في الصفحة'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ حدث خطأ: {str(e)}'))