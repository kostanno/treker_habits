from django.core.management.base import BaseCommand
from scripts.wait_for_db import wait_for_db, wait_for_redis

class Command(BaseCommand):
    help = 'Ожидание доступности базы данных и Redis'

    def handle(self, *args, **options):
        if wait_for_db() and wait_for_redis():
            self.stdout.write(self.style.SUCCESS('Все сервисы доступны!'))
        else:
            self.stderr.write(self.style.ERROR('Не все сервисы доступны'))
            raise SystemExit(1)