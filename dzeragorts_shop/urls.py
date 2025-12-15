"""
Սա նախագծի ամբողջական URL-ների կենտրոնական ֆայլն է։
Այստեղ միացվում են տարբեր հավելվածների URL ուղիները։

Django-ն մշակում է URL-ները հետևյալ հերթականությամբ.
1. Օգտատերը առցանց մուտք է գործում որոշակի URL-ով
2. Django-ն ստուգում է այս ֆայլը
3. Եթե URL-ը սկսվում է 'admin/'-ով, ապա ուղղվում է ադմին պանել
4. Եթե URL-ը դատարկ է (''), ապա ուղղվում է shop հավելված
5. Կատարվում է համապատասխան view ֆունկցիայի կանչ
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django-ի ադմինիստրատիվ վահանակ
    path('admin/', admin.site.urls),

    # Միացնում ենք shop հավելվածի բոլոր URL ուղիները
    path('', include('shop.urls')),
]

# Կարգավորում՝ մեդիա ֆայլերը ցուցադրելու համար (միայն development ռեժիմում)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
