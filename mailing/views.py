from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Message, Mailing, Client
from .forms import MessageForm, MailingForm
from .services import send_mailing


# === Управление сообщениями ===
def message_list(request):
    messages_list = Message.objects.all().order_by('-created_at')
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
    mailings = Mailing.objects.all().order_by('-start_datetime')
    return render(request, 'mailing/mailing_list.html', {'mailings': mailings})


def mailing_create(request):
    if request.method == 'POST':
        form = MailingForm(request.POST)
        if form.is_valid():
            mailing = form.save()
            messages.success(request, 'Рассылка успешно создана.')
            return redirect('mailing:mailing_list')
    else:
        form = MailingForm()
    return render(request, 'mailing/mailing_form.html', {'form': form, 'title': 'Создать рассылку'})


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

def home(request):
    # Общее количество рассылок
    total_mailings = Mailing.objects.count()

    # Количество активных рассылок (статус 'started')
    active_mailings = Mailing.objects.filter(status='started').count()

    # Количество уникальных получателей
    unique_clients = Client.objects.count()

    context = {
        'total_mailings': total_mailings,
        'active_mailings': active_mailings,
        'unique_clients': unique_clients,
    }

    return render(request, 'mailing/home.html', context)