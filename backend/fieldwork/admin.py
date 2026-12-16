from django.contrib import admin
from . import models

for m in (models.Profile, models.Crop, models.Field, models.Machine, models.Material,
          models.WorkType, models.WorkOrder, models.WorkOrderMaterial, models.StockMovement):
    admin.site.register(m)
