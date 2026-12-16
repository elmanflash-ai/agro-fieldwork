# Модель данных

## Диаграмма ER-1. Логическая модель данных
**Назначение:** показать сущности, ключи и связи. Исходник: `diagrams/data-model-1.mmd`.

```mermaid
erDiagram
  USER ||--|| PROFILE : has
  CROP ||--o{ FIELD : "выращивается на"
  FIELD ||--o{ WORK_ORDER : "обрабатывается по"
  WORK_TYPE ||--o{ WORK_ORDER : "определяет"
  MACHINE ||--o{ WORK_ORDER : "используется в"
  USER ||--o{ WORK_ORDER : "автор"
  USER ||--o{ WORK_ORDER : "исполнитель"
  WORK_ORDER ||--o{ WORK_ORDER_MATERIAL : "содержит"
  MATERIAL ||--o{ WORK_ORDER_MATERIAL : "расходуется в"
  MATERIAL ||--o{ STOCK_MOVEMENT : "движется"
  WORK_ORDER |o--o{ STOCK_MOVEMENT : "порождает"
  PROFILE { int id PK
    int user_id FK
    string role }
  CROP { int id PK
    string name }
  FIELD { int id PK
    string name
    decimal area_ha
    int crop_id FK }
  MACHINE { int id PK
    string name
    string reg_number
    bool is_active }
  MATERIAL { int id PK
    string name
    string unit
    decimal stock
    decimal max_rate_per_ha }
  WORK_TYPE { int id PK
    string name }
  WORK_ORDER { int id PK
    int field_id FK
    int work_type_id FK
    int machine_id FK
    int author_id FK
    int executor_id FK
    datetime start_at
    datetime end_at
    string status
    text manager_comment }
  WORK_ORDER_MATERIAL { int id PK
    int order_id FK
    int material_id FK
    decimal quantity }
  STOCK_MOVEMENT { int id PK
    int material_id FK
    int order_id FK
    decimal delta
    datetime created_at }
```

**Комментарий.** Модель содержит восемь предметных сущностей (помимо стандартного пользователя) и отражает структуру наряда: он связывает поле, вид работ, технику, автора и исполнителя. Связь «Наряд — Материал» многие-ко-многим реализована ассоциативной сущностью WorkOrderMaterial, у которой есть собственный атрибут «количество». Справочные сущности — Crop, WorkType, Machine, Material. Движения по складу фиксируют каждое изменение остатка и ссылаются на наряд, который их вызвал (связь необязательна, например для ручной корректировки). Ключевые ограничения: уникальность пары «наряд — материал», уникальность гос. номера техники, неотрицательность остатка. Модель поддерживает бизнес-процесс: наряд проходит статусы, а при завершении порождает записи StockMovement. Через API передаются наряды с вложенными позициями материалов и справочники; React-интерфейс отображает их в таблице и форме создания.

## Описание сущностей

| Сущность | Назначение | Идентификатор | Основные атрибуты | Связи | Ограничения | Реализация |
|---|---|---|---|---|---|---|
| Profile | Роль пользователя | id (автоинкремент) | role (enum, да) | 1:1 с User | Один профиль на пользователя | `fieldwork.Profile` / `fieldwork_profile` |
| Crop | Культура | id | name (varchar, да) | 1:N с Field | name уникально | `Crop` |
| Field | Поле | id | name, area_ha (да), crop_id | N:1 Crop, 1:N WorkOrder | area_ha > 0, name уникально | `Field` |
| Machine | Техника | id | name, reg_number, is_active | 1:N WorkOrder | reg_number уникален; неактивную нельзя назначить | `Machine` |
| Material | Материал и остаток | id | name, unit, stock, max_rate_per_ha | 1:N WorkOrderMaterial, 1:N StockMovement | stock ≥ 0, max_rate_per_ha > 0 | `Material` |
| WorkType | Вид работ | id | name | 1:N WorkOrder | name уникально | `WorkType` |
| WorkOrder | Наряд (заявка) | id | field, work_type, machine, author, executor, start_at, end_at, status, manager_comment | N:1 к справочникам и User; 1:N WorkOrderMaterial | end_at > start_at; отсутствие пересечений по технике; допустимые переходы статусов | `WorkOrder` |
| WorkOrderMaterial | Позиция материала в наряде (M:N) | id | order, material, quantity | N:1 WorkOrder, N:1 Material | quantity > 0; уникальность (order, material); норма на га | `WorkOrderMaterial` |
| StockMovement | Журнал склада | id | material, order, delta, created_at, comment | N:1 Material, N:1 WorkOrder (необяз.) | Запись только через списание | `StockMovement` |

## Словарь данных (ключевые сущности)

| Сущность | Атрибут | Тип | Обязательность | Пример | Назначение |
|---|---|---|---|---|---|
| WorkOrder | id | integer | Да | 42 | Идентификатор наряда |
| WorkOrder | start_at | datetime | Да | 2026-09-15 10:00 | Начало работ |
| WorkOrder | end_at | datetime | Да | 2026-09-15 16:00 | Окончание работ |
| WorkOrder | status | varchar (enum) | Да | pending | Состояние заявки |
| WorkOrder | machine_id | foreign key | Да | 2 | Назначенная техника |
| WorkOrder | manager_comment | text | Нет | Уточнить норму | Причина возврата |
| WorkOrderMaterial | quantity | decimal(12,2) | Да | 1000.00 | Плановое количество материала |
| Material | stock | decimal(12,2) | Да | 20000.00 | Остаток на складе |
| Material | max_rate_per_ha | decimal(8,2) | Да | 300.00 | Допустимая норма на гектар |
| Field | area_ha | decimal(8,2) | Да | 120.00 | Площадь поля |
| StockMovement | delta | decimal(12,2) | Да | -1000.00 | Изменение остатка |

**Согласованность:** ER-диаграмма, Django-модели (`backend/fieldwork/models.py`), миграции и DFD (хранилища D1–D4) описывают одни и те же сущности. Отличие: на ER сущность `User` показана Django-пользователем, а роль вынесена в `Profile`.
