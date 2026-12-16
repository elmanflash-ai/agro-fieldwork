from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from fieldwork.models import Crop, Field, Machine, Material, Profile, WorkType

User = get_user_model()


class Command(BaseCommand):
    help = "Загрузка демонстрационных данных"

    def handle(self, *args, **options):
        users = [("admin", "admin123", "admin"), ("agro", "agro123", "agronomist"),
                 ("boss", "boss123", "manager"), ("driver", "driver123", "operator"),
                 ("driver2", "driver123", "operator")]
        for username, pwd, role in users:
            u, created = User.objects.get_or_create(username=username)
            if created:
                u.set_password(pwd)
            if role == "admin":
                u.is_staff = u.is_superuser = True
            u.save()
            Profile.objects.update_or_create(user=u, defaults={"role": role})
        wheat, _ = Crop.objects.get_or_create(name="Озимая пшеница")
        corn, _ = Crop.objects.get_or_create(name="Кукуруза")
        Field.objects.get_or_create(name="Поле №1", defaults={"area_ha": 120, "crop": wheat})
        Field.objects.get_or_create(name="Поле №2", defaults={"area_ha": 80, "crop": corn})
        for n, r in [("МТЗ-82", "А101АА"), ("К-700", "А202АА"), ("John Deere 8R", "А303АА")]:
            Machine.objects.get_or_create(reg_number=r, defaults={"name": n})
        for n, unit, stock, rate in [("Аммиачная селитра", "кг", 20000, 300),
                                     ("Гербицид «Магнум»", "кг", 150, 0.02),
                                     ("Семена кукурузы", "кг", 3000, 25)]:
            Material.objects.get_or_create(name=n, defaults={"unit": unit, "stock": stock, "max_rate_per_ha": rate})
        for n in ["Сев", "Внесение удобрений", "Обработка СЗР", "Уборка"]:
            WorkType.objects.get_or_create(name=n)
        self.stdout.write(self.style.SUCCESS("Демо-данные загружены"))
