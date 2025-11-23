from django.core.mail import send_mail
from django.utils import timezone
from .models import Mailing, MailingLog, Client

def send_mailing(mailing_id):
    """
    Отправляет рассылку по ID.
    Создаёт одну запись MailingLog на всю попытку (не на каждого клиента).
    """
    try:
        mailing = Mailing.objects.get(id=mailing_id)
        clients = mailing.clients.all()

        if not clients:
            log = MailingLog.objects.create(
                mailing=mailing,
                status='failed',
                server_response='Не указаны получатели.'
            )
            return False

        # Отправляем письмо каждому клиенту
        for client in clients:
            try:
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    from_email=None,
                    recipient_list=[client.email],
                    fail_silently=False,
                )
            except Exception as e:
                # Одна ошибка — вся рассылка "не успешна"
                log = MailingLog.objects.create(
                    mailing=mailing,
                    status='failed',
                    server_response=f"Ошибка при отправке на {client.email}: {str(e)}"
                )
                return False

        # Если всё успешно
        log = MailingLog.objects.create(
            mailing=mailing,
            status='success',
            server_response='OK'
        )

        # Обновляем статус рассылки
        if mailing.status == 'created':
            mailing.status = 'started'
            mailing.save()

        return True

    except Mailing.DoesNotExist:
        MailingLog.objects.create(
            mailing_id=mailing_id,
            status='failed',
            server_response='Рассылка не найдена.'
        )
        return False
    except Exception as e:
        MailingLog.objects.create(
            mailing_id=mailing_id,
            status='failed',
            server_response=f'Неизвестная ошибка: {str(e)}'
        )
        return False