from django.urls import path
from . import views

app_name = 'mailing'

urlpatterns = [
    # Сообщения
    path('messages/', views.message_list, name='message_list'),
    path('create/', views.message_create, name='message_create'),
    path('edit/<int:pk>/', views.message_edit, name='message_edit'),
    path('delete/<int:pk>/', views.message_delete, name='message_delete'),
    path('', views.home, name='home'),

    # Рассылки
    path('mailings/', views.mailing_list, name='mailing_list'),
    path('mailings/create/', views.mailing_create, name='mailing_create'),
    path('mailings/edit/<int:pk>/', views.mailing_edit, name='mailing_edit'),
    path('mailings/delete/<int:pk>/', views.mailing_delete, name='mailing_delete'),
    path('mailings/send/<int:pk>/', views.send_mailing_view, name='send_mailing'),
    path('mailings/<int:pk>/', views.mailing_detail, name='mailing_detail'),

    path('manager/mailings/', views.manager_mailing_list, name='manager_mailing_list'),
    path('manager/mailings/disable/<int:pk>/', views.disable_mailing, name='disable_mailing'),
]