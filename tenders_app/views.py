from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.db import models  
from .models import Tender, ExchangeRate
def dashboard(request):
    # جلب جميع المناقصات
    tenders = Tender.objects.all().order_by('closing_date')
    
    # ---- التصفية حسب الحالة ----
    status_filter = request.GET.get('status')
    if status_filter and status_filter != 'all':
        tenders = tenders.filter(status=status_filter)
    
    # ---- البحث النصي ----
    search_query = request.GET.get('search')
    if search_query:
        tenders = tenders.filter(
            models.Q(tender_number__icontains=search_query) |
            models.Q(issuing_entity__icontains=search_query)
        )
    
    # ---- الإحصائيات (دون تصفية) ----
    total = Tender.objects.count()
    draft = Tender.objects.filter(status='draft').count()
    submitted = Tender.objects.filter(status='submitted').count()
    won = Tender.objects.filter(status='won').count()
    lost = Tender.objects.filter(status='lost').count()
    
    # ---- سعر الصرف ----
    try:
        syp_rate = ExchangeRate.objects.get(currency='SYP')
        usd_rate = syp_rate.rate_to_usd
    except ExchangeRate.DoesNotExist:
        usd_rate = None

    for tender in tenders:
        if tender.bid_value and usd_rate:
            if tender.currency == 'SYP':
                tender.value_in_usd = round(tender.bid_value / usd_rate, 2)
            elif tender.currency == 'USD':
                tender.value_in_usd = tender.bid_value
            else:
                tender.value_in_usd = tender.bid_value
        else:
            tender.value_in_usd = None

    context = {
        'tenders': tenders,
        'total': total,
        'draft': draft,
        'submitted': submitted,
        'won': won,
        'lost': lost,
        'usd_rate': usd_rate,
        # للاحتفاظ بقيم التصفية في القالب
        'current_status': status_filter or 'all',
        'search_query': search_query or '',
    }
    return render(request, 'tenders/dashboard.html', context)
def tender_detail(request, tender_id):
    tender = get_object_or_404(Tender, id=tender_id)
    # جلب سجلات المتابعة لهذه المناقصة
    timelines = tender.timelines.all().order_by('-created_at')
    # جلب المستندات المرتبطة بحساب هذه المناقصة
    documents = tender.account.documents.all()
    
    # حساب القيمة بالدولار (نفس المنطق المستخدم في dashboard)
    try:
        syp_rate = ExchangeRate.objects.get(currency='SYP')
        usd_rate = syp_rate.rate_to_usd
    except ExchangeRate.DoesNotExist:
        usd_rate = None

    if tender.bid_value and usd_rate:
        if tender.currency == 'SYP':
            tender.value_in_usd = round(tender.bid_value / usd_rate, 2)
        elif tender.currency == 'USD':
            tender.value_in_usd = tender.bid_value
        else:
            tender.value_in_usd = tender.bid_value
    else:
        tender.value_in_usd = None

    context = {
        'tender': tender,
        'timelines': timelines,
        'documents': documents,
    }
    return render(request, 'tenders/tender_detail.html', context)