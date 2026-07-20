import threading
import webview
import os
import sys
import time

# إعدادات Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tenders_project.settings')

def run_django_server():
    """تشغيل خادم Django في خيط منفصل"""
    from django.core.management import execute_from_command_line
    # --noreload مهم جداً لمنع تكرار فتح النوافذ
    sys.argv = ['manage.py', 'runserver', '127.0.0.1:8000', '--noreload']
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    # 1. تشغيل الخادم في الخلفية
    server_thread = threading.Thread(target=run_django_server, daemon=True)
    server_thread.start()

    # 2. الانتظار ثانية حتى يتهيأ الخادم
    time.sleep(2)

    # 3. فتح نافذة التطبيق (بدون أزرار المتصفح المزعجة)
    webview.create_window(
        title='🏗️ مدير المناقصات',          # اسم البرنامج الذي سيظهر أعلى النافذة
        url='http://127.0.0.1:8000',        # رابط التطبيق المحلي
        width=1300,
        height=800,
        resizable=True,
        fullscreen=False,
        confirm_close=True                  # يسألك عند الإغلاق: "هل أنت متأكد؟"
    )
    
    # 4. تشغيل الواجهة (سيتم إغلاق البرنامج عند إغلاق هذه النافذة)
    webview.start()