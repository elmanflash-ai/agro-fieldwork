from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Profile(models.Model):
    class Role(models.TextChoices):
        AGRONOMIST = "agronomist", "Агроном"
        MANAGER = "manager", "Руководитель"
        OPERATOR = "operator", "Механизатор"
        ADMIN = "admin", "Администратор"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.AGRONOMIST)

    def __str__(self):
        return f"{self.user} ({self.role})"


class Crop(models.Model):
    name = models.CharField("Культура", max_length=100, unique=True)

    def __str__(self):
        return self.name


class Field(models.Model):
    name = models.CharField("Название поля", max_length=100, unique=True)
    area_ha = models.DecimalField("Площадь, га", max_digits=8, decimal_places=2, validators=[MinValueValidator(0.01)])
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="fields")

    def __str__(self):
        return self.name


class Machine(models.Model):
    name = models.CharField("Техника", max_length=100)
    reg_number = models.CharField("Гос./инв. номер", max_length=30, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} {self.reg_number}"


class Material(models.Model):
    name = models.CharField("Материал", max_length=100, unique=True)
    unit = models.CharField("Ед. изм.", max_length=10, default="кг")
    stock = models.DecimalField("Остаток на складе", max_digits=12, decimal_places=2, default=0,
                                validators=[MinValueValidator(0)])
    max_rate_per_ha = models.DecimalField("Макс. норма на га", max_digits=8, decimal_places=2,
                                          validators=[MinValueValidator(0.01)])

    def __str__(self):
        return self.name


class WorkType(models.Model):
    name = models.CharField("Вид работ", max_length=100, unique=True)

    def __str__(self):
        return self.name


class WorkOrder(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "На согласовании"
        RETURNED = "returned", "Возвращена на доработку"
        APPROVED = "approved", "Согласована"
        IN_PROGRESS = "in_progress", "В работе"
        DONE = "done", "Выполнена"

    field = models.ForeignKey(Field, on_delete=models.PROTECT, related_name="orders")
    work_type = models.ForeignKey(WorkType, on_delete=models.PROTECT, related_name="orders")
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, related_name="orders")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="authored_orders")
    executor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="assigned_orders")
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    manager_comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Наряд #{self.pk}"


class WorkOrderMaterial(models.Model):
    order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="items")
    material = models.ForeignKey(Material, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])

    class Meta:
        unique_together = ("order", "material")


class StockMovement(models.Model):
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="movements")
    order = models.ForeignKey(WorkOrder, on_delete=models.PROTECT, null=True, blank=True, related_name="movements")
    delta = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    comment = models.CharField(max_length=200, blank=True)
