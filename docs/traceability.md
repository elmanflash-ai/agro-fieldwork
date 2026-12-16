# Матрица трассируемости

## Функции IDEF0
| Артефакт | Где описан | Где реализован |
|---|---|---|
| A1 Вести справочники | idef0.md (A0) | `Crop/Field/Machine/Material/WorkType ViewSet`, Django admin |
| A2 Формировать заявку | idef0.md (A0) | `POST /api/orders/`, `WorkOrderSerializer.validate`, форма «Создать заявку» в React |
| A3 Согласовывать заявку (A31–A33) | idef0.md (A3) | `approve`, `reject`, `check_stock`; кнопки в таблице нарядов |
| A4 Выполнять наряд и списывать | idef0.md (A0) | `start`, `complete`, `write_off` |

## Сущности ER
| Сущность | Описана | Реализация |
|---|---|---|
| Profile | data-model.md | `fieldwork.Profile` / `fieldwork_profile` |
| Crop, Field, Machine, Material, WorkType | data-model.md | одноимённые модели / таблицы `fieldwork_*` |
| WorkOrder, WorkOrderMaterial | data-model.md | `WorkOrder`, `WorkOrderMaterial` |
| StockMovement | data-model.md | `StockMovement` |

## Потоки данных DFD
| Поток | Реализация |
|---|---|
| данные заявки | `POST /api/orders/` |
| решение, комментарий | `POST /orders/{id}/approve|reject/` |
| отметка начала и завершения | `POST /orders/{id}/start|complete/` |
| данные справочников | `/api/<справочник>/` |
| D1 Справочники / D2 Наряды / D3 Материалы / D4 Движения | таблицы Crop, Field, Machine, WorkType / WorkOrder / Material / StockMovement |
| статус и комментарий, назначенные наряды | `GET /api/orders/` (с учётом роли) |

## Задачи BPMN
| Задача | Тип | Реализация |
|---|---|---|
| Создать заявку | Человек + ИС | Форма React, `POST /orders/` |
| Проверить занятость техники и нормы | Автоматически | `WorkOrderSerializer.validate` |
| Проверить заявку и остатки | Человек + ИС | `approve` + `check_stock` |
| Исправить заявку | Человек | `PUT /orders/{id}/` (статус → «На согласовании») |
| Начать/завершить наряд | Человек + ИС | `start` / `complete` |
| Списать материалы | Автоматически | `write_off` |

## Перспективное развитие
Интеграция с метеослужбой и справочником СЗР, импорт остатков из учётной системы склада, отчёты и аналитика, уведомления, приход материалов.
