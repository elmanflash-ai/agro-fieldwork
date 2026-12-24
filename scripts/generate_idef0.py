from pathlib import Path
from html import escape

OUT = Path("docs/diagrams")
OUT.mkdir(exist_ok=True, parents=True)

def start(w, h, title):
    global s
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" fill="#222"/></marker></defs>',
        f'<rect width="{w}" height="{h}" fill="white"/>',
        f'<rect x="15" y="15" width="{w-30}" height="{h-30}" fill="none" stroke="#333"/>'
    ]
    text(w/2, 55, title, 26)

def text(x, y, value, size=17):
    for i, line in enumerate(value.split("\n")):
        s.append(
            f'<text x="{x}" y="{y+i*(size+5)}" '
            f'font-family="Arial, sans-serif" font-size="{size}" '
            f'text-anchor="middle" fill="#111">{escape(line)}</text>'
        )

def block(x,y,w,h,name,num):
    s.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        'fill="#edf3f8" stroke="#222" stroke-width="2"/>'
    )
    text(x+w/2,y+38,name,19)
    text(x+w-30,y+h-15,num,16)

def arrow(*points):
    p = " ".join(f"{x},{y}" for x,y in points)
    s.append(
        f'<polyline points="{p}" fill="none" stroke="#222" '
        'stroke-width="1.7" marker-end="url(#arrow)"/>'
    )

def save(n):
    s.append('</svg>')
    (OUT/f"idef0-{n}.svg").write_text("\n".join(s))

# A-0
start(1200,760,"IDEF0 — A-0. Контекстная диаграмма")

block(390,300,420,155,
      "Планировать и учитывать\nполевые работы","A0")

text(600,110,
     "Агротехнический регламент\nНормы внесения\nПравила согласования\nСезонный график")
arrow((600,200),(600,300))

text(190,320,"Потребность в работах\nДанные о ресурсах")
arrow((45,378),(390,378))

text(1000,290,
     "Согласованные и\nвыполненные наряды\nДвижения по складу\nОтчёт о выполнении")
arrow((810,378),(1155,378))

text(600,625,
     "Агроном, руководитель,\nмеханизатор, администратор\nИнформационная система")
arrow((600,600),(600,455))

save(1)

# A0
start(1800,920,"IDEF0 — A0. Декомпозиция функций")

xs = [200,590,980,1370]
names = [
    "Вести\nсправочники",
    "Формировать\nзаявку",
    "Согласовывать\nзаявку",
    "Выполнять наряд\nи списывать материалы"
]
controls = [
    "Правила учёта\nи нормы",
    "Нормы внесения\nЗанятость техники",
    "Регламент\nсогласования",
    "График работ\nОстатки склада"
]
roles = [
    "Администратор\nИС",
    "Агроном\nИС",
    "Руководитель\nИС",
    "Механизатор\nИС"
]

for i,x in enumerate(xs):
    block(x,350,240,135,names[i],f"A{i+1}")
    text(x+120,110,controls[i],17)
    arrow((x+120,160),(x+120,350))
    text(x+120,790,roles[i],17)
    arrow((x+120,765),(x+120,485))

text(105,375,"Данные о\nресурсах",15)
arrow((35,420),(200,420))

text(100,560,"Потребность\nв работе",15)
arrow((35,605),(550,605),(550,450),(590,450))

labels = [
    "Справочники",
    "Заявка",
    "Согласованный\nнаряд"
]
for i in range(3):
    arrow((xs[i]+240,410),(xs[i+1],410))
    text((xs[i]+240+xs[i+1])/2,365,labels[i],14)

# Обратные связи
arrow((1220,450),(1270,450),(1270,245),
      (750,245),(750,350))
text(1000,230,"Возврат с комментарием",16)

arrow((1610,450),(1660,450),(1660,300),
      (1140,300),(1140,350))
text(1450,285,"Актуальные остатки",16)

arrow((1610,390),(1765,390))
text(1685,340,"Выполненный\nнаряд",14)

arrow((1610,470),(1740,470),(1740,570))
text(1660,605,"Движения по складу\nОтчёт о выполнении",15)

save(2)

# A3
start(1500,800,"IDEF0 — A3. Согласование заявки")

xs = [200,630,1060]
names = [
    "Проверить остатки\nматериалов",
    "Принять\nрешение",
    "Зафиксировать\nрешение"
]
controls = [
    "Остатки склада",
    "Регламент согласования",
    "Допустимые статусы\nОбязательный комментарий"
]
roles = [
    "Информационная\nсистема",
    "Руководитель",
    "Информационная\nсистема"
]

for i,x in enumerate(xs):
    block(x,320,240,140,names[i],f"A3{i+1}")
    text(x+120,125,controls[i],17)
    arrow((x+120,180),(x+120,320))
    text(x+120,690,roles[i],17)
    arrow((x+120,660),(x+120,460))

text(105,350,"Заявка на\nсогласовании",15)
arrow((35,390),(200,390))

arrow((90,390),(90,535),(590,535),
      (590,435),(630,435))

arrow((440,380),(630,380))
text(535,340,"Результат\nпроверки",15)

arrow((870,380),(1060,380))
text(965,340,"Решение и\nкомментарий",15)

arrow((1300,390),(1465,390))
text(1380,295,
     "Согласованная\nили возвращённая\nзаявка",15)

save(3)

print("Все три SVG-диаграммы созданы.")
