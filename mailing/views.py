from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.cache import cache
from .decorators import manager_required
from .models import Message, Mailing, Client, MailingLog
from .forms import MessageForm, MailingForm
from .services import send_mailing


# === Управление сообщениями ===
def message_list(request):
    messages_list = Message.objects.filter(owner=request.user)
    return render(request, 'mailing/message_list.html', {'messages': messages_list})


def message_create(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сообщение успешно создано.')
            return redirect('mailing:message_list')
    else:
        form = MessageForm()
    return render(request, 'mailing/message_form.html', {'form': form, 'title': 'Создать сообщение'})


def message_edit(request, pk):
    message = get_object_or_404(Message, pk=pk)
    if request.method == 'POST':
        form = MessageForm(request.POST, instance=message)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сообщение успешно обновлено.')
            return redirect('mailing:message_list')
    else:
        form = MessageForm(instance=message)
    return render(request, 'mailing/message_form.html', {'form': form, 'title': 'Редактировать сообщение'})


def message_delete(request, pk):
    message = get_object_or_404(Message, pk=pk)
    if request.method == 'POST':
        message.delete()
        messages.success(request, 'Сообщение успешно удалено.')
        return redirect('mailing:message_list')
    return render(request, 'mailing/message_confirm_delete.html', {'message': message})


# === Управление рассылками ===
def mailing_list(request):
    mailings = Mailing.objects.filter(owner=request.user)
    return render(request, 'mailing/mailing_list.html', {'mailings': mailings})


def mailing_create(request):
    if request.method == 'POST':
        form = MailingForm(request.POST)
        if form.is_valid():
            mailing = form.save(commit=False)
            mailing.owner = request.user  # ← Назначаем владельца
            mailing.save()
            form.save_m2m()  # если есть ManyToMany
            return redirect('mailing:mailing_list')
    else:
        form = MailingForm()
    return render(request, 'mailing/mailing_form.html', {'form': form})


def mailing_edit(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == 'POST':
        form = MailingForm(request.POST, instance=mailing)
        if form.is_valid():
            form.save()
            messages.success(request, 'Рассылка успешно обновлена.')
            return redirect('mailing:mailing_list')
    else:
        form = MailingForm(instance=mailing)
    return render(request, 'mailing/mailing_form.html', {'form': form, 'title': 'Редактировать рассылку'})


def mailing_delete(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == 'POST':
        mailing.delete()
        messages.success(request, 'Рассылка успешно удалена.')
        return redirect('mailing:mailing_list')
    return render(request, 'mailing/mailing_confirm_delete.html', {'mailing': mailing})

def send_mailing_view(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    success = send_mailing(mailing.id)
    if success:
        messages.success(request, f'Рассылка "{mailing}" успешно отправлена.')
    else:
        messages.error(request, f'Ошибка при отправке рассылки "{mailing}".')
    return redirect('mailing:mailing_list')

def mailing_detail(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    return render(request, 'mailing/mailing_detail.html', {'mailing': mailing})

@login_required
def home(request):
    user = request.user

    # Ключ кеша — уникален для каждого пользователя
    cache_key = f"home_stats_{user.id}"
    stats = cache.get(cache_key)

    if stats is None:
        mailings = Mailing.objects.filter(owner=user)
        stats = {
            'total_mailings': mailings.count(),
            'active_mailings': mailings.filter(status='started').count(),
            'successful_attempts': MailingLog.objects.filter(mailing__owner=user, status='success').count(),
            'failed_attempts': MailingLog.objects.filter(mailing__owner=user, status='failed').count(),
            'unique_clients': Client.objects.filter(mailing__owner=user).distinct().count(),
        }
        cache.set(cache_key, stats, 60 * 15)  # 15 минут

    # Все рассылки пользователя
    mailings = Mailing.objects.filter(owner=user)

    # Общее количество рассылок
    total_mailings = mailings.count()

    # Активные рассылки
    active_mailings = mailings.filter(status='started').count()

    # Уникальные получатели
    unique_clients = Client.objects.filter(mailing__owner=user).distinct().count()

    # Статистика по попыткам
    logs = MailingLog.objects.filter(mailing__owner=user)

    successful_attempts = logs.filter(status='success').count()
    failed_attempts = logs.filter(status='failed').count()
    total_sent = successful_attempts  # Одна попытка = одна рассылка (все письма в ней)

    context = {
        'total_mailings': total_mailings,
        'active_mailings': active_mailings,
        'unique_clients': unique_clients,
        'successful_attempts': successful_attempts,
        'failed_attempts': failed_attempts,
        'total_sent': total_sent,
    }

    return render(request, 'mailing/home.html', context)

@manager_required
def manager_mailing_list(request):
    mailings = Mailing.objects.all()  # Все рассылки
    return render(request, 'mailing/manager_mailing_list.html', {'mailings': mailings})

@manager_required
def disable_mailing(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if mailing.status == 'started':
        mailing.status = 'completed'
        mailing.save()
        messages.success(request, f'Рассылка "{mailing}" отключена.')
    return redirect('mailing:manager_mailing_list')

@manager_required
def block_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if not user.is_superuser:
        user.is_active = False
        user.save()
        messages.success(request, f'Пользователь {user.email} заблокирован.')
    return redirect('mailing:manager_user_list')

