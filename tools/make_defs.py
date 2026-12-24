#!/usr/bin/env python3
"""Writes data/units/*.tres and data/buildings/*.tres from the balance table below. Sizes come from the building json files."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIDE = dict(ussr='ussr', usa='usa', ger='germany')

# id: ru, en, hint ru, hint en, hp, dmg, reload, pen, armour, speed, (men, fuel), limit, extra
T = {
 'ussr_tank_01': ('Т-26', 'T-26', 'Дешёвый лёгкий танк против пехоты', 'Cheap light tank against infantry', 350, 70, 3.5, 45, (18, 15, 15), 7, (200, 40), 6),
 'ussr_tank_02': ('БТ-7', 'BT-7', 'Очень быстрый, броня тонкая', 'Very fast, thin armour', 350, 70, 3.5, 45, (22, 15, 12), 12, (220, 50), 6),
 'ussr_tank_03': ('Т-70', 'T-70', 'Низкий лёгкий танк с крепким лбом', 'Low light tank with a tough front', 420, 70, 4, 50, (50, 20, 20), 9, (230, 50), 7),
 'ussr_tank_04': ('Т-34-76', 'T-34-76', 'Быстрый средний танк с наклонной бронёй', 'Fast medium tank with sloped armour', 750, 150, 5, 85, (80, 55, 45), 9, (360, 100), 11),
 'ussr_tank_05': ('Т-34-85', 'T-34-85', 'Т-34 с мощной пушкой, бьёт «Тигра» в борт', 'T-34 with a stronger gun, beats a Tiger from the side', 850, 180, 5.5, 125, (90, 55, 45), 9, (420, 130), 13),
 'ussr_tank_06': ('КВ-1', 'KV-1', 'Тяжёлый танк: толстая броня, медленный', 'Heavy tank: thick armour, slow', 1050, 150, 5.5, 85, (100, 80, 70), 6, (460, 150), 15),
 'ussr_tank_07': ('КВ-2', 'KV-2', 'Гаубица 152 мм сносит дома и отряды, долго заряжает', '152 mm howitzer wrecks buildings and squads, slow to load', 1100, 380, 12, 90, (100, 80, 70), 4, (520, 180), 17),
 'ussr_tank_08': ('ИС-2', 'IS-2', 'Самая крепкая броня, пушка 122 мм', 'The strongest armour, 122 mm gun', 1300, 320, 10, 165, (170, 100, 70), 6, (580, 210), 18),
 'ussr_tank_09': ('СУ-85', 'SU-85', 'Истребитель танков без башни, целится корпусом', 'Tank destroyer without a turret, aims with the hull', 700, 180, 5.5, 125, (85, 50, 45), 9, (380, 110), 12, dict(arc=12)),
 'ussr_tank_10': ('ИСУ-152', 'ISU-152', 'Тяжёлая самоходка: один выстрел решает много', 'Heavy assault gun: one shot settles a lot', 1150, 450, 14, 130, (130, 90, 60), 5, (580, 210), 18, dict(arc=10)),
 'usa_tank_01': ('M3A1 Stuart', 'M3A1 Stuart', 'Быстрый лёгкий танк, часто стреляет', 'Fast light tank, fires quickly', 380, 60, 3, 50, (45, 25, 25), 10, (210, 45), 6),
 'usa_tank_02': ('M24 Chaffee', 'M24 Chaffee', 'Лёгкий, но с пушкой 75 мм', 'Light, but carries a 75 mm gun', 480, 150, 5, 80, (45, 25, 20), 11, (290, 75), 8),
 'usa_tank_03': ('M3 Lee', 'M3 Lee', 'Пушка 75 мм в борту: наводится корпусом', '75 mm gun in the hull side: aims with the hull', 700, 150, 5, 75, (65, 40, 40), 7, (320, 90), 10, dict(arc=16, hull_gun=True)),
 'usa_tank_04': ('M4A1 Sherman', 'M4A1 Sherman', 'Надёжный средний танк, быстро заряжает', 'Reliable medium tank, reloads fast', 720, 150, 4.6, 80, (76, 40, 40), 8, (360, 100), 11, dict(aim=.76)),
 'usa_tank_05': ('M4A3E8 Sherman', 'M4A3E8 Sherman', 'Длинная 76-мм пушка, хороший ход', 'Long 76 mm gun, good drive', 850, 170, 5, 120, (95, 42, 40), 9, (420, 130), 13),
 'usa_tank_06': ('M4A3E2 Jumbo', 'M4A3E2 Jumbo', 'Штурмовой «Шерман» с толстым лбом', 'Assault Sherman with a very thick front', 1150, 150, 4.5, 80, (160, 85, 40), 6, (500, 170), 16),
 'usa_tank_07': ('M26 Pershing', 'M26 Pershing', 'Тяжёлый танк с 90-мм пушкой', 'Heavy tank with a 90 mm gun', 1200, 240, 6.5, 165, (155, 80, 50), 7, (570, 200), 18),
 'usa_tank_08': ('M10', 'M10', 'Истребитель танков, башня без крыши', 'Tank destroyer, open turret', 600, 170, 5, 120, (60, 25, 20), 8, (330, 95), 10),
 'usa_tank_09': ('M18 Hellcat', 'M18 Hellcat', 'Самая быстрая машина, брони почти нет', 'The fastest vehicle, almost no armour', 500, 170, 5, 120, (20, 15, 12), 14, (330, 90), 10),
 'usa_tank_10': ('M36 Jackson', 'M36 Jackson', 'Пробивает тяжёлые танки издалека', 'Goes through heavy tanks at long range', 620, 240, 6.5, 165, (60, 25, 20), 8, (400, 130), 13),
 'ger_tank_01': ('Pz. II', 'Pz. II', 'Автопушка 20 мм косит пехоту', '20 mm autocannon mows down infantry', 330, 30, 1, 30, (32, 18, 18), 8, (190, 40), 5),
 'ger_tank_02': ('Pz. 38(t)', 'Pz. 38(t)', 'Лёгкий танк с 37-мм пушкой', 'Light tank with a 37 mm gun', 380, 55, 3, 42, (45, 25, 20), 8, (210, 45), 6),
 'ger_tank_03': ('Pz. III L', 'Pz. III L', None, None, 620, 90, 3.5, 75, (65, 30, 40), 8, (310, 85), 10),
 'ger_tank_04': ('Pz. IV H', 'Pz. IV H', 'Основной средний танк, сильная пушка', 'Main medium tank, strong gun', 780, 170, 5, 125, (82, 38, 22), 8, (390, 115), 12),
 'ger_tank_05': ('Panther G', 'Panther G', 'Крепкий лоб и лучшая пушка, слабый борт', 'Tough front and a superb gun, weak sides', 1000, 180, 5, 170, (150, 48, 42), 9, (540, 180), 17),
 'ger_tank_06': ('Tiger I', 'Tiger I', None, None, 1250, 240, 6.5, 150, (110, 82, 80), 6, (560, 200), 18),
 'ger_tank_07': ('Tiger II', 'Tiger II', 'Самый тяжёлый танк, лоб почти не пробить', 'The heaviest tank, its front is almost safe', 1500, 260, 7, 210, (220, 90, 80), 5, (680, 270), 22),
 'ger_tank_08': ('StuG III G', 'StuG III G', 'Низкая самоходка: дёшево и точно', 'Low assault gun: cheap and accurate', 650, 170, 5, 125, (85, 32, 45), 7, (340, 95), 10, dict(arc=12)),
 'ger_tank_09': ('Jagdpanther', 'Jagdpanther', 'Засадный истребитель тяжёлых танков', 'Ambush killer of heavy tanks', 1000, 260, 7, 210, (160, 52, 42), 8, (600, 220), 19, dict(arc=11)),
 'ger_tank_10': ('Hetzer', 'Hetzer', 'Маленькая самоходка с крепким лбом', 'Small tank destroyer with a tough front', 520, 170, 5.5, 125, (110, 20, 20), 7, (310, 80), 9, dict(arc=10)),
}
OPEN = ('usa_tank_08', 'usa_tank_09', 'usa_tank_10')

W = dict(ussr=dict(r='mosin', smg='ppsh', mg='dp27', sn='mosin_pu', mor='mortar82', at='ptrd', p='tt'),
         usa=dict(r='garand', smg='thompson', mg='m1919', sn='m1903a4', mor='mortar60', at='bazooka', p='m1carbine'),
         ger=dict(r='kar98', smg='mp40', mg='mg42', sn='kar98_zf', mor='mortar80', at='panzerschreck', p='p38'))
# no: ru, en, hints, cost, limit, train time, speed, weapons, grenade, smoke, extra
I = {
 '01': ('Стрелки', 'Riflemen', 'Основная пехота: винтовки, захват точек', 'Main infantry: rifles, takes points', (140, 0, 0), 6, 8, 4.2, 'r r r r r smg', 90, False, dict(role='rifle')),
 '02': ('Штурмовики', 'Assault squad', 'Ближний бой, связки гранат, дымы. Нужна казарма', 'Close combat, grenade bundles, smoke. Needs barracks', (170, 15, 0), 5, 11, 4.7, 'smg smg smg smg smg', 170, True, dict(role='assault', needs='barracks')),
 '03': ('Пулемётчики', 'Machine gunners', 'Прижимают врага к земле', 'Pin the enemy down', (160, 15, 0), 4, 11, 3.9, 'mg r r', 0, False, dict(role='mg')),
 '04': ('Снайперы', 'Snipers', 'Бьют издалека, незаметны вдали. Нужна казарма', 'Shoot from afar, hidden at a distance. Need barracks', (190, 20, 0), 2, 14, 4.2, 'sn smg', 0, False, dict(role='sniper', needs='barracks', stealth=True, sight=88)),
 '05': ('Сапёры', 'Sappers', 'Строят, чинят, ставят дым', 'Build, repair, lay smoke', (150, 0, 0), 4, 10, 4.2, 'smg smg r r', 110, True, dict(role='sapper', engineer=True)),
 '06': ('Миномётчики', 'Mortar crew', 'Огонь через дома по видимым целям. Вблизи беззащитны', 'Fire over houses at visible targets. Helpless up close', (210, 30, 0), 3, 15, 3.7, 'mor r r', 0, False, dict(role='mortar')),
 '07': ('Истребители танков', 'Tank hunters', 'Бьют технику вблизи, лучше в борт', 'Hit vehicles at close range, best from the side', (180, 25, 0), 4, 12, 4.3, 'at at r r', 150, False, dict(role='at')),
 '08': ('Медики', 'Medics', 'Лечат отряды рядом и возвращают раненых. Не стреляют', 'Heal squads nearby and bring back the wounded. Do not shoot', (130, 0, 0), 2, 10, 4.6, 'none', 0, False, dict(role='medic')),
 '09': ('Офицер', 'Officer', 'Рядом с ним точнее стреляют и не бегут. Нужна казарма', 'Troops nearby shoot better and never flee. Needs barracks', (160, 10, 0), 3, 12, 4.3, 'p smg smg', 0, False, dict(role='officer', needs='barracks', sight=66)),
 '10': ('Экипаж', 'Tank crew', 'Спасся из подбитой машины. Доведите до штаба', 'Escaped from a knocked-out vehicle. Bring them home', (0, 0, 0), 3, 1, 4.6, 'p', 0, False, dict(role='crew')),
}
SPEC = {   # army differences
 'ussr_inf_03': dict(w='mg r r'), 'ussr_inf_07': dict(w='ptrd ptrd ppsh ppsh', grenade=190.),
 'usa_inf_02': dict(ru='Десантники', en='Paratroopers', w='thompson thompson m3 m3 garand'), 'usa_inf_05': dict(w='m3 m3 garand garand'), 'usa_inf_06': dict(w='mortar60 m1carbine m1carbine'),
 'usa_inf_09': dict(w='m1carbine thompson thompson'), 'usa_inf_10': dict(w='m3'), 'usa_inf_07': dict(w='bazooka bazooka garand garand'),
 'ger_inf_02': dict(w='stg44 stg44 mp40 mp40 mp40'), 'ger_inf_07': dict(w='panzerschreck panzerfaust kar98 kar98'),
}

GUNS = {
 'ussr_bld_09': dict(damage=45., pen=48., reload=.42, gun_range=72., accuracy=.9, arc=180., clip=5), 'usa_bld_09': dict(damage=48., pen=52., reload=.45, gun_range=72., accuracy=.9, arc=180., clip=4),
 'ger_bld_09': dict(damage=200., pen=150., reload=7.5, gun_range=90., accuracy=1.0, arc=180.),
 'ussr_bld_10': dict(damage=160., pen=95., reload=4.6, gun_range=86., accuracy=1.05, arc=60.), 'usa_bld_10': dict(damage=260., pen=90., reload=7.5, gun_range=90., accuracy=.95, arc=60.),
 'ger_bld_10': dict(damage=175., pen=125., reload=5.2, gun_range=86., accuracy=1.05, arc=60.),
}
B = {
 '01': ('hq', 'Штаб', 'Headquarters', 'Вызов пехоты и пополнение отрядов. Без штаба есть 60 секунд', 'Calls infantry, refills squads. Without it you have 60 seconds', 3000, (400, 0, 0), 50),
 '02': ('barracks', 'Казарма', 'Barracks', 'Открывает штурмовиков, снайперов и офицера, пополняет отряды', 'Unlocks assault troops, snipers and the officer, refills squads', 1200, (200, 0, 0), 30),
 '03': ('shop', 'Мастерская', 'Workshop', 'Открывает танки, чинит технику рядом', 'Unlocks tanks, repairs vehicles nearby', 1500, (260, 0, 40), 45),
 '04': ('ammo', 'Склад боеприпасов', 'Ammo depot', '+10 боеприпасов в минуту. При гибели взрывается', '+10 ammo per minute. Explodes when lost', 700, (160, 0, 0), 25),
 '05': ('fuel', 'Склад топлива', 'Fuel depot', '+7 топлива в минуту. При гибели горит', '+7 fuel per minute. Burns when lost', 600, (180, 0, 0), 25),
 '06': ('hospital', 'Госпиталь', 'Hospital', 'Лечит отряды в радиусе 25 метров', 'Heals squads within 25 metres', 800, (180, 0, 0), 30),
 '07': ('comms', 'Узел связи', 'Signals post', 'Открывает тяжёлые танки, артиллерию и авиаразведку', 'Unlocks heavy tanks, artillery and air recon', 700, (240, 40, 40), 45),
 '08': ('bunker', 'ДЗОТ', 'Log bunker', 'Пулемёт за толстыми стенами, сектор вперёд', 'Machine gun behind thick walls, fires forward', 1800, (180, 30, 0), 30),
 '09': ('aa', 'Зенитка', 'Anti-aircraft gun', 'Сбивает разведчика, стреляет вокруг по лёгким целям', 'Shoots down recon planes, fires all round at light targets', 700, (220, 30, 0), 35),
 '10': ('gun', 'Пушка в окопе', 'Dug-in gun', 'Бьёт танки и дома, сектор 120 градусов', 'Hits tanks and buildings, 120 degree sector', 800, (300, 30, 0), 40),
}
BX = {'ger_bld_08': ('ДОТ', 'Pillbox'), 'usa_bld_08': ('Пулемётное гнездо', 'Machine-gun nest'), 'ger_bld_09': ('Зенитка 88 мм', '88 mm flak', 'Бьёт танки и разведчика, вращается кругом. Против пехоты слаба', 'Hits tanks and recon planes, turns all round. Weak against infantry'),
      'ussr_bld_09': ('Зенитка 37 мм', '37 mm flak'), 'usa_bld_09': ('Зенитка 40 мм', '40 mm flak'), 'ussr_bld_10': ('ЗиС-3 в окопе', 'ZiS-3 position'), 'ger_bld_10': ('Pak 40 в окопе', 'Pak 40 position'),
      'usa_bld_10': ('Гаубица 105 мм', '105 mm howitzer', 'Сносит дома и отряды, сектор 120 градусов', 'Wrecks buildings and squads, 120 degree sector')}


def q(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, str): return '"%s"' % v
    if isinstance(v, tuple): return ('Vector3i' if all(isinstance(x, int) for x in v) else 'Vector3' if len(v) == 3 else 'Vector2') + '(%s)' % ', '.join(str(x) for x in v)
    if isinstance(v, list): return 'PackedStringArray(%s)' % ', '.join('"%s"' % x for x in v)
    return repr(v)


def write(path, cls, script, d):
    open(f'{ROOT}/{path}', 'w').write(f'[gd_resource type="Resource" script_class="{cls}" load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://scripts/defs/{script}.gd" id="1"]\n\n[resource]\nscript = ExtResource("1")\n' + ''.join(f'{k} = {q(v)}\n' for k, v in d.items()))


KEEP = ('ussr_tank_04', 'ussr_tank_06', 'ger_tank_03', 'ger_tank_06')      # tuned by bot matches earlier, not touched here
for k, v in T.items():
    if k in KEEP: continue
    ru, en, hr, he, hp, dm, rl, pen, ar, sp, (c, f), lim, *x = v
    heavy = lim >= 13
    d = dict(id=k, side=SIDE[k[:-8]], kind='tank', name_ru=ru, name_en=en, hint_ru=hr + ('. Нужна связь' if heavy else ''), hint_en=he + ('. Needs a signals post' if heavy else ''), model=f'res://assets/models/tanks/{k}.glb', cost=(c, 0, f), limit=lim,
             train_time=float(round(10 + lim * 1.6)), speed=float(sp), sight=62. if heavy else 60. if sp > 9 else 56., needs='comms' if heavy else '', hp=float(hp), damage=float(dm), reload=float(rl), pen=float(pen), armor=tuple(float(a) for a in ar),
             gun_range=88. if pen >= 150 else 84. if pen >= 115 else 78. if dm >= 90 else 72., accuracy=x[0].pop('aim') if x and 'aim' in x[0] else 1. if pen >= 115 else .92 if dm < 300 else .85, turret_speed=float({True: 18, False: 36}[heavy or dm > 300]), turn_speed=float(round(24 + sp * 2.4)), heavy=heavy, **(x[0] if x else {}))
    if 'arc' in d: d['arc'] = float(d['arc'])
    write(f'data/units/{k}.tres', 'UnitDef', 'unit_def', d)
for a in W:
    for no, (ru, en, hr, he, cost, lim, tt, sp, w, gr, sm, x) in I.items():
        k = f'{a}_inf_{no}'
        s = SPEC.get(k, {})
        ws = [W[a].get(n, n) for n in s.get('w', w).split()]
        x = {a_: float(b) if a_ == 'sight' else b for a_, b in x.items()}
        write(f'data/units/{k}.tres', 'UnitDef', 'unit_def', dict(id=k, side=SIDE[a], kind='inf', name_ru=s.get('ru', ru), name_en=s.get('en', en), hint_ru=hr, hint_en=he, model=f'res://assets/models/soldiers/{k}.glb', cost=cost, limit=lim, train_time=float(tt), speed=sp,
              **({'sight': 58.} | x), men={'08': 2, '10': 3}.get(no, len(ws)), weapons=ws, grenade=float(s.get('grenade', gr)), smoke=sm))
    for no, (kind, ru, en, hr, he, hp, cost, tt) in B.items():
        k = f'{a}_bld_{no}'
        n = BX.get(k, ())
        ru, en, hr, he = tuple(n) + (ru, en, hr, he)[len(n):]
        half = (4.5, 3.5)
        try:
            f = json.load(open(f'{ROOT}/assets/models/buildings/{k}.json'))['foot']
            half = (round(max(max(abs(r[0]), abs(r[2])) for r in f), 1), round(max(max(abs(r[1]), abs(r[3])) for r in f), 1))
        except FileNotFoundError: print('no json yet:', k)
        path = f'data/buildings/{k}.tres'
        if os.path.exists(f'{ROOT}/{path}') and no in ('01', '03', '04', '05', '08') and a != 'usa': continue
        write(path, 'BuildingDef', 'building_def', dict(id=k, side=SIDE[a], kind=kind, name_ru=ru, name_en=en, hint_ru=hr, hint_en=he, model=f'res://assets/models/buildings/{k}.glb', hp=float(hp), cost=cost, build_time=float(tt),
              income=(0., 10., 0.) if kind == 'ammo' else (0., 0., 7.) if kind == 'fuel' else (0., 0., 0.), half=half, **GUNS.get(k, {})))
