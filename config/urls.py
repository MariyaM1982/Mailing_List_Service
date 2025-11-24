from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('mailing.urls')),
    path('', lambda request: redirect('mailing:message_list'), name='home'),
    path('accounts/', include('allauth.urls')),
]
