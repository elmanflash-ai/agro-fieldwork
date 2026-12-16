from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("crops", views.CropViewSet)
router.register("fields", views.FieldViewSet)
router.register("machines", views.MachineViewSet)
router.register("materials", views.MaterialViewSet)
router.register("work-types", views.WorkTypeViewSet)
router.register("orders", views.WorkOrderViewSet, basename="order")
router.register("stock-movements", views.StockMovementViewSet)

urlpatterns = [
    path("auth/token/", obtain_auth_token),
    path("auth/me/", views.me),
    path("", include(router.urls)),
]
