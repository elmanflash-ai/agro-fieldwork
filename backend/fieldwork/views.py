from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import (Crop, Field, Machine, Material, StockMovement, WorkOrder, WorkType)
from .permissions import AdminWriteAuthenticatedRead, get_role
from .serializers import (CropSerializer, FieldSerializer, MachineSerializer, MaterialSerializer,
                          StockMovementSerializer, UserSerializer, WorkOrderSerializer,
                          WorkTypeSerializer, check_stock, write_off)


class RefViewSet(viewsets.ModelViewSet):
    permission_classes = [AdminWriteAuthenticatedRead]


class CropViewSet(RefViewSet):
    queryset = Crop.objects.all()
    serializer_class = CropSerializer
    search_fields = ["name"]


class FieldViewSet(RefViewSet):
    queryset = Field.objects.select_related("crop")
    serializer_class = FieldSerializer
    search_fields = ["name"]
    filterset_fields = ["crop"]


class MachineViewSet(RefViewSet):
    queryset = Machine.objects.all()
    serializer_class = MachineSerializer
    search_fields = ["name", "reg_number"]


class MaterialViewSet(RefViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    search_fields = ["name"]


class WorkTypeViewSet(RefViewSet):
    queryset = WorkType.objects.all()
    serializer_class = WorkTypeSerializer


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.all().order_by("-created_at")
    serializer_class = StockMovementSerializer
    filterset_fields = ["material", "order"]

    def get_queryset(self):
        if get_role(self.request.user) not in ("admin", "manager"):
            raise PermissionDenied("Движения по складу доступны руководителю и администратору.")
        return super().get_queryset()


class WorkOrderViewSet(viewsets.ModelViewSet):
    serializer_class = WorkOrderSerializer
    filterset_fields = ["status", "field", "machine", "work_type", "executor"]
    search_fields = ["field__name", "machine__name", "manager_comment"]
    ordering_fields = ["start_at", "created_at", "status"]

    def get_queryset(self):
        qs = WorkOrder.objects.select_related("field", "machine", "work_type", "author", "executor") \
            .prefetch_related("items__material")
        user, role = self.request.user, get_role(self.request.user)
        if role == "agronomist":
            return qs.filter(author=user)
        if role == "operator":
            return qs.filter(executor=user)
        if role in ("manager", "admin"):
            return qs
        return qs.none()

    def _require(self, *roles):
        if get_role(self.request.user) not in roles:
            raise PermissionDenied("Недостаточно прав для этого действия.")

    def perform_create(self, serializer):
        self._require("agronomist", "admin")
        serializer.save(author=self.request.user)

    def _editable(self, order):
        role = get_role(self.request.user)
        if role == "admin":
            return
        if role != "agronomist" or order.author_id != self.request.user.id:
            raise PermissionDenied("Редактировать наряд может только его автор.")
        if order.status not in (WorkOrder.Status.PENDING, WorkOrder.Status.RETURNED):
            raise PermissionDenied("Согласованный наряд нельзя изменять.")

    def perform_update(self, serializer):
        self._editable(serializer.instance)
        serializer.save()

    def perform_destroy(self, instance):
        self._editable(instance)
        instance.delete()

    def _transition(self, order, roles, allowed_from, new_status):
        self._require(*roles)
        if order.status != allowed_from:
            raise serializers.ValidationError(f"Недопустимый переход из статуса «{order.get_status_display()}».")
        order.status = new_status
        order.save()

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        order = self.get_object()
        self._require("manager", "admin")
        check_stock(order) if order.status == WorkOrder.Status.PENDING else None
        self._transition(order, ("manager", "admin"), WorkOrder.Status.PENDING, WorkOrder.Status.APPROVED)
        order.manager_comment = request.data.get("comment", "")
        order.save()
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        order = self.get_object()
        comment = request.data.get("comment", "").strip()
        if not comment:
            raise serializers.ValidationError({"comment": "Укажите причину возврата."})
        self._transition(order, ("manager", "admin"), WorkOrder.Status.PENDING, WorkOrder.Status.RETURNED)
        order.manager_comment = comment
        order.save()
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        order = self.get_object()
        if get_role(request.user) == "operator" and order.executor_id != request.user.id:
            raise PermissionDenied("Это не ваш наряд.")
        self._transition(order, ("operator", "admin"), WorkOrder.Status.APPROVED, WorkOrder.Status.IN_PROGRESS)
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        order = self.get_object()
        if get_role(request.user) == "operator" and order.executor_id != request.user.id:
            raise PermissionDenied("Это не ваш наряд.")
        self._require("operator", "admin")
        if order.status != WorkOrder.Status.IN_PROGRESS:
            raise serializers.ValidationError("Завершить можно только наряд «В работе».")
        write_off(order)
        order.status = WorkOrder.Status.DONE
        order.save()
        return Response(self.get_serializer(order).data)


@api_view(["GET"])
def me(request):
    return Response(UserSerializer(request.user).data)
