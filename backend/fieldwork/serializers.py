from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import (Crop, Field, Machine, Material, StockMovement, WorkOrder,
                     WorkOrderMaterial, WorkType)
from .permissions import get_role

User = get_user_model()


class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = "__all__"


class FieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Field
        fields = "__all__"


class MachineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Machine
        fields = "__all__"


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = "__all__"


class WorkTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkType
        fields = "__all__"


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "first_name", "last_name", "role")

    def get_role(self, obj):
        return get_role(obj)


class OrderItemSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = WorkOrderMaterial
        fields = ("id", "material", "material_name", "quantity")


class WorkOrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, required=False)
    author_name = serializers.CharField(source="author.username", read_only=True)
    field_name = serializers.CharField(source="field.name", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    work_type_name = serializers.CharField(source="work_type.name", read_only=True)
    executor_name = serializers.CharField(source="executor.username", read_only=True)

    class Meta:
        model = WorkOrder
        fields = ("id", "field", "field_name", "work_type", "work_type_name", "machine", "machine_name",
                  "author", "author_name", "executor", "executor_name", "start_at", "end_at", "status",
                  "manager_comment", "created_at", "items")
        read_only_fields = ("author", "status", "manager_comment", "created_at")

    def validate(self, attrs):
        inst = self.instance
        start = attrs.get("start_at", getattr(inst, "start_at", None))
        end = attrs.get("end_at", getattr(inst, "end_at", None))
        machine = attrs.get("machine", getattr(inst, "machine", None))
        field = attrs.get("field", getattr(inst, "field", None))
        executor = attrs.get("executor", getattr(inst, "executor", None))

        if start and end and end <= start:
            raise serializers.ValidationError({"end_at": "Окончание должно быть позже начала."})
        if machine and not machine.is_active:
            raise serializers.ValidationError({"machine": "Техника выведена из эксплуатации."})
        if executor and get_role(executor) != "operator":
            raise serializers.ValidationError({"executor": "Исполнитель должен иметь роль «Механизатор»."})

        if machine and start and end:
            busy = WorkOrder.objects.filter(
                machine=machine, start_at__lt=end, end_at__gt=start,
                status__in=[WorkOrder.Status.PENDING, WorkOrder.Status.APPROVED, WorkOrder.Status.IN_PROGRESS],
            )
            if inst:
                busy = busy.exclude(pk=inst.pk)
            if busy.exists():
                raise serializers.ValidationError({"machine": "Техника уже занята в выбранный период."})

        for item in attrs.get("items", []):
            limit = item["material"].max_rate_per_ha * field.area_ha
            if item["quantity"] > limit:
                raise serializers.ValidationError(
                    {"items": f"Норма по «{item['material'].name}» превышает допустимую (макс. {limit} {item['material'].unit})."})
        return attrs

    def _save_items(self, order, items):
        order.items.all().delete()
        for item in items:
            WorkOrderMaterial.objects.create(order=order, **item)

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items", [])
        order = WorkOrder.objects.create(**validated_data)
        self._save_items(order, items)
        return order

    @transaction.atomic
    def update(self, instance, validated_data):
        items = validated_data.pop("items", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if instance.status == WorkOrder.Status.RETURNED:
            instance.status = WorkOrder.Status.PENDING  # повторная подача после доработки
        instance.save()
        if items is not None:
            self._save_items(instance, items)
        return instance


def check_stock(order):
    for item in order.items.select_related("material"):
        if item.quantity > item.material.stock:
            raise serializers.ValidationError(
                f"Недостаточно «{item.material.name}» на складе (нужно {item.quantity}, есть {item.material.stock}).")


@transaction.atomic
def write_off(order):
    for item in order.items.select_related("material").select_for_update():
        material = item.material
        if item.quantity > material.stock:
            raise serializers.ValidationError(f"Недостаточно «{material.name}» на складе.")
        material.stock = material.stock - Decimal(item.quantity)
        material.save()
        StockMovement.objects.create(material=material, order=order, delta=-item.quantity,
                                     comment=f"Списание по наряду #{order.pk}")
