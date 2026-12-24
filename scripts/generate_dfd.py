from pathlib import Path
from html import escape
import subprocess

OUT = Path("docs/diagrams")
OUT.mkdir(parents=True, exist_ok=True)

s = []

def start(w, h, title):
    s.clear()
    s.extend([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" fill="#222"/></marker></defs>',
        f'<rect width="{w}" height="{h}" fill="white"/>',
        f'<rect x="15" y="15" width="{w-30}" height="{h-30}" fill="none" stroke="#333"/>'
    ])
    text(w/2, 55, title, 28)

def text(x, y, value, size=17):
    for i, line in enumerate(value.split("\n")):
        s.append(
            f'<text x="{x}" y="{y+i*(size+5)}" '
            f'font-family="Arial, sans-serif" font-size="{size}" '
            f'text-anchor="middle" fill="#111">{escape(line)}</text>'
        )

def entity(x, y, w, h, name):
    s.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        'fill="#edf3f8" stroke="#222" stroke-width="2"/>'
    )
    text(x+w/2, y+h/2+6, name, 20)

def process(x, y, rx, ry, name):
    s.append(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" '
        'fill="#edf3f8" stroke="#222" stroke-width="2"/>'
    )
    lines = name.count("\n")+1
    text(x, y-(lines-1)*13+6, name, 21)

def arrow(*points):
    p = " ".join(f"{x},{y}" for x,y in points)
    s.append(
        f'<polyline points="{p}" fill="none" stroke="#222" '
        'stroke-width="1.8" marker-end="url(#arrow)"/>'
    )

def save(n):
    s.append('</svg>')
    svg = OUT/f"dfd-{n}.svg"
    png = OUT/f"dfd-{n}.png"
    svg.write_text("\n".join(s), encoding="utf-8")
    subprocess.run([
        "rsvg-convert", "-z", "2",
        "-o", str(png), str(svg)
    ], check=True)

start(1600, 900, "DFD-0. Контекстная диаграмма")

entity(65, 200, 220, 100, "Агроном")
entity(65, 610, 220, 100, "Механизатор")
entity(1315, 200, 220, 100, "Руководитель")
entity(1315, 610, 220, 100, "Администратор")

process(800, 455, 185, 140,
        "0. Информационная\nсистема полевых работ")

arrow((285,225),(550,225),(550,395),(633,395))
text(420,210,"Данные заявки")

arrow((622,420),(495,420),(495,275),(285,275))
text(440,455,"Статусы, комментарии,\nошибки",16)

arrow((285,635),(550,635),(550,515),(633,515))
text(420,595,"Начало и завершение\nработ",16)

arrow((662,548),(590,548),(590,685),(285,685))
text(435,720,"Наряды, статусы, ошибки",16)

arrow((1315,225),(1050,225),(1050,395),(967,395))
text(1180,210,"Решение и комментарий")

arrow((978,420),(1105,420),(1105,275),(1315,275))
text(1170,455,"Заявки и остатки")

arrow((1315,635),(1050,635),(1050,515),(967,515))
text(1180,595,"Данные справочников")

arrow((938,548),(1010,548),(1010,685),(1315,685))
text(1170,720,"Справочники и журнал склада",16)

save(1)
print("DFD-0 создана в SVG и PNG.")

# DFD-1
from math import sqrt

def store(x,y,w,h,name):
    s.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        'fill="#edf3f8" stroke="#222" stroke-width="2"/>'
    )
    s.append(
        f'<line x1="{x+42}" y1="{y}" x2="{x+42}" '
        f'y2="{y+h}" stroke="#222" stroke-width="2"/>'
    )
    code, label = name.split(" ",1)
    text(x+21,y+h/2+6,code,16)
    text(x+42+(w-42)/2,y+h/2+6,label,18)

start(1900,1800,"DFD-1. Декомпозиция системы")

text(200,110,"Внешние сущности",20)
text(950,110,"Процессы системы",20)
text(1680,110,"Хранилища данных",20)

def section(top, name, users, stores):
    cy = top+180
    rx, ry = 185, 140
    process(950,cy,rx,ry,name)

    def port(y,side):
        return 950+side*rx*sqrt(1-((y-cy)/ry)**2)

    def group(items,side):
        count = len(items)
        for i,(label,flows) in enumerate(items):
            y = cy+(i-(count-1)/2)*100
            x = 60 if side == -1 else 1530
            w = 280 if side == -1 else 310
            h = 74

            if side == -1:
                entity(x,y-h/2,w,h,label)
            else:
                store(x,y-h/2,w,h,label)

            for j,(caption,incoming) in enumerate(flows):
                yy = y+(j-(len(flows)-1)/2)*32
                py = cy+(yy-cy)*0.78
                px = port(py,side)
                ex = x+w if side == -1 else x
                mx = 590 if side == -1 else 1300
                pts = [(ex,yy),(mx,yy),(mx,py),(px,py)]

                if not incoming:
                    pts.reverse()

                arrow(*pts)
                tx = (ex+mx)/2
                text(tx,yy-9,caption,15)

    group(users,-1)
    group(stores,1)

section(140,
    "1. Проверить\nзаявку",
    [
        ("Агроном",[
            ("Данные заявки",True),
            ("Ошибки и статус",False)
        ])
    ],
    [
        ("D1 Справочники",[
            ("Справочные данные",True)
        ]),
        ("D2 Наряды",[
            ("Занятость техники",True),
            ("Проверенная заявка",False)
        ]),
        ("D3 Материалы и склад",[
            ("Нормы внесения",True)
        ])
    ])

section(540,
    "2. Согласовать\nзаявку",
    [
        ("Руководитель",[
            ("Решение и комментарий",True),
            ("Заявки и остатки",False)
        ]),
        ("Агроном",[
            ("Статус и комментарий",False)
        ])
    ],
    [
        ("D2 Наряды",[
            ("Заявки",True),
            ("Статус заявки",False)
        ]),
        ("D3 Материалы и склад",[
            ("Остатки",True)
        ])
    ])

section(940,
    "3. Выполнить наряд\nи списать материалы",
    [
        ("Механизатор",[
            ("Начало и завершение работ",True),
            ("Наряды, статусы, ошибки",False)
        ])
    ],
    [
        ("D2 Наряды",[
            ("Данные нарядов",True),
            ("Статус наряда",False)
        ]),
        ("D3 Материалы и склад",[
            ("Остатки",True),
            ("Новые остатки",False)
        ]),
        ("D4 Журнал склада",[
            ("Движения материалов",False)
        ])
    ])

section(1340,
    "4. Вести\nсправочники",
    [
        ("Администратор",[
            ("Данные справочников",True),
            ("Справочники и журнал склада",False)
        ])
    ],
    [
        ("D1 Справочники",[
            ("Справочные данные",True),
            ("Изменения",False)
        ]),
        ("D3 Материалы и склад",[
            ("Материалы",True),
            ("Изменения",False)
        ]),
        ("D4 Журнал склада",[
            ("Журнал движений",True)
        ])
    ])

text(950,1740,
    "Повторяющиеся обозначения относятся к одним и тем же сущностям и хранилищам.",17)

save(2)
print("DFD-1 создана в SVG и PNG.")
