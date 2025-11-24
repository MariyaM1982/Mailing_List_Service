from django.core.management.base import BaseCommand
from django.core.exceptions import ObjectDoesNotExist
from mailing.services import send_mailing

class Command(BaseCommand):
    help = "Отправить рассылку по ID"

    def add_arguments(self, parser):
        parser.add_argument('mailing_id', type=int, help='ID рассылки')

    def handle(self, *args, **options):
        mailing_id = options['mailing_id']
        self.stdout.write(f"Попытка отправить рассылку ID={mailing_id}...")
        success = send_mailing(mailing_id)
        if success:
            self.stdout.write(
                self.style.SUCCESS(f"Рассылка {mailing_id} успешно отправлена.")
            )
        else:
            self.stdout.write(
                self.style.ERROR(f"Ошибка при отправке рассылки {mailing_id}.")
            )