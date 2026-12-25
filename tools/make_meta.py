"""Writes data/generals.json, data/shop.json and data/missions.json (own texts, invented names).

python3 tools/make_meta.py
Keys of `mods` are factors used by scripts/sim/battle.gd (Battle.mul): 1.1 = ten per cent more.
"""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')


def save(n, x):
    json.dump(x, open(f'{D}/{n}.json', 'w'), ensure_ascii=False, indent=1)
    print(n, len(x) if isinstance(x, list) else {k: len(v) for k, v in x.items()})


# ---------------------------------------------------------------- generals: 8 for each army, all people are invented
# branch, name ru/en, passive text ru/en, mods, skill name ru/en, skill text ru/en, cooldown, what it does
G = {
 'ussr': [
  ('infantry', 'Степан Громов', 'Stepan Gromov', 'Пехота дешевле на 12% и стреляет точнее на 6%', 'Infantry costs 12% less and shoots 6% better', {'cost_inf': .88, 'inf_acc': 1.06},
   'Общая атака', 'General assault', '20 секунд пехота бежит быстрее на 30% и почти не прижимается огнём', 'For 20 seconds infantry runs 30% faster and is hardly pinned', 95,
   [{'kind': 'buff', 't': 20, 'calm': 1, 'mods': {'inf_speed': 1.3, 'inf_sup': .4, 'inf_acc': 1.1}}]),
  ('artillery', 'Андрей Вихров', 'Andrei Vikhrov', 'Артналёт дешевле на 30% и готов на 25% раньше', 'Artillery strikes cost 30% less and are ready 25% sooner', {'arty_cost': .7, 'arty_cd': .75},
   'Реактивный залп', 'Rocket salvo', '24 ракеты накрывают большую площадь', '24 rockets cover a wide area', 110,
   [{'kind': 'shells', 'n': 24, 'spread': 10, 'gap': .16, 'dmg': 135, 'r': 5.2, 'delay': 3.2}]),
  ('tanks', 'Михаил Броневой', 'Mikhail Bronevoi', 'Танки быстрее на 8% и заряжают быстрее на 5%', 'Tanks drive 8% faster and load 5% faster', {'tank_speed': 1.08, 'tank_reload': .95},
   'Танковый прорыв', 'Tank breakthrough', '22 секунды танки быстрее на 35% и заряжают быстрее на 25%', 'For 22 seconds tanks drive 35% faster and load 25% faster', 105,
   [{'kind': 'buff', 't': 22, 'mods': {'tank_speed': 1.35, 'tank_reload': .75, 'tank_move': 1.4}}]),
  ('air', 'Николай Соколовский', 'Nikolai Sokolovsky', 'Разведка дешевле на 40% и длится на 25% дольше', 'Reconnaissance costs 40% less and lasts 25% longer', {'recon_cost': .6, 'recon_t': 1.25},
   'Штурмовики', 'Ground attack', 'Два штурмовика сбрасывают 10 бомб вдоль дороги', 'Two attack planes drop 10 bombs along a line', 115,
   [{'kind': 'bombs', 'planes': 2, 'n': 10, 'spread': 2.2, 'line': 42, 'gap': .13, 'dmg': 170, 'r': 5.4}]),
  ('engineer', 'Иван Мостовой', 'Ivan Mostovoi', 'Постройки дешевле на 20% и строятся на 25% быстрее', 'Buildings cost 20% less and go up 25% faster', {'cost_bld': .8, 'build': 1.25},
   'Ремонтная бригада', 'Repair brigade', 'Вся техника и постройки сразу чинятся на 45%', 'All vehicles and buildings are repaired by 45% at once', 100,
   [{'kind': 'repair', 'k': .45, 'tanks': 1, 'blds': 1}]),
  ('supply', 'Семён Обозов', 'Semyon Obozov', 'Приход людей, боеприпасов и топлива больше на 8%', 'Income of men, ammunition and fuel is 8% higher', {'inc_men': 1.08, 'inc_ammo': 1.08, 'inc_fuel': 1.08},
   'Эшелон', 'Supply train', 'Сразу +120 людей, +45 боеприпасов и +50 топлива', '+120 men, +45 ammunition and +50 fuel at once', 110,
   [{'kind': 'give', 'res': [120, 45, 50]}]),
  ('recon', 'Глеб Дозоров', 'Gleb Dozorov', 'Все отряды видят дальше на 15%', 'All squads see 15% further', {'sight': 1.15},
   'Засада', 'Ambush', '22 секунды видно всех врагов, наш огонь точнее на 20%', 'For 22 seconds all enemies are seen and our fire is 20% better', 105,
   [{'kind': 'see', 't': 22}, {'kind': 'buff', 't': 22, 'mods': {'inf_acc': 1.2, 'tank_acc': 1.2}}]),
  ('defence', 'Фёдор Стойков', 'Fyodor Stoikov', 'Постройки крепче на 25%, отряды меньше прижимаются огнём', 'Buildings are 25% stronger, squads are pinned less', {'bld_hp': 1.25, 'inf_sup': .85},
   'Стоять насмерть', 'Stand fast', '22 секунды пехота и постройки получают на 40% меньше урона', 'For 22 seconds infantry and buildings take 40% less damage', 105,
   [{'kind': 'buff', 't': 22, 'calm': 1, 'mods': {'inf_hurt': .6, 'bld_hurt': .6}}]),
 ],
 'usa': [
  ('infantry', 'Walter Hayes', 'Walter Hayes', 'Пехота дешевле на 8%, раненые сами лечатся вне боя', 'Infantry costs 8% less and heals by itself out of combat', {'cost_inf': .92, 'medkit': 1.6},
   'Десант', 'Paratroopers', 'К штабу сразу прибывают штурмовики и пулемётчики', 'An assault squad and a machine-gun squad arrive at the headquarters', 120,
   [{'kind': 'squads', 'ids': ['usa_inf_02', 'usa_inf_03']}]),
  ('artillery', 'George Whitlock', 'George Whitlock', 'Артналёт: на 3 снаряда больше', 'Artillery strikes fire 3 more shells', {'arty_n': 1.34},
   'Одновременный залп', 'Time on target', '14 снарядов падают почти в одну секунду', '14 shells land almost in the same second', 110,
   [{'kind': 'shells', 'n': 14, 'spread': 6.5, 'gap': .04, 'dmg': 185, 'r': 6, 'delay': 4.2}]),
  ('tanks', 'Raymond Steele', 'Raymond Steele', 'Танки дешевле на 10%', 'Tanks cost 10% less', {'cost_tank': .9},
   'Подвижная группа', 'Mobile group', '24 секунды танки быстрее на 30%, на ходу стреляют метко', 'For 24 seconds tanks drive 30% faster and shoot well on the move', 100,
   [{'kind': 'buff', 't': 24, 'mods': {'tank_speed': 1.3, 'tank_move': 1.8, 'tank_reload': .85}}]),
  ('air', 'Charles Beckett', 'Charles Beckett', 'Разведка готова на 35% раньше и дешевле на 25%', 'Reconnaissance is ready 35% sooner and costs 25% less', {'recon_cd': .65, 'recon_cost': .75},
   'Ковровый удар', 'Carpet bombing', 'Три бомбардировщика сбрасывают 16 бомб широкой полосой', 'Three bombers drop 16 bombs in a wide strip', 125,
   [{'kind': 'bombs', 'planes': 3, 'n': 16, 'spread': 5, 'line': 52, 'gap': .10, 'dmg': 150, 'r': 5.6}]),
  ('engineer', 'Henry Calloway', 'Henry Calloway', 'Постройки дешевле на 15% и крепче на 10%', 'Buildings cost 15% less and are 10% stronger', {'cost_bld': .85, 'bld_hp': 1.1},
   'Сапёрный батальон', 'Engineer battalion', 'Техника чинится на 40%, постройки на 60%', 'Vehicles are repaired by 40%, buildings by 60%', 100,
   [{'kind': 'repair', 'k': .4, 'tanks': 1, 'blds': 1}, {'kind': 'repair', 'k': .2, 'blds': 1}]),
  ('supply', 'Arthur Dunmore', 'Arthur Dunmore', 'Топлива и боеприпасов приходит на 15% больше', 'Income of fuel and ammunition is 15% higher', {'inc_ammo': 1.15, 'inc_fuel': 1.15},
   'Автоколонна', 'Truck convoy', 'Сразу +100 людей, +60 боеприпасов и +60 топлива', '+100 men, +60 ammunition and +60 fuel at once', 110,
   [{'kind': 'give', 'res': [100, 60, 60]}]),
  ('recon', 'Edward Lockhart', 'Edward Lockhart', 'Отряды видят дальше на 12%, танки точнее на 4%', 'Squads see 12% further, tanks shoot 4% better', {'sight': 1.12, 'tank_acc': 1.04},
   'Полная картина', 'Full picture', '30 секунд видно всех врагов', 'All enemies are seen for 30 seconds', 90,
   [{'kind': 'see', 't': 30}]),
  ('defence', 'Samuel Thorne', 'Samuel Thorne', 'Броня танков крепче на 5%, пехота получает на 6% меньше урона', 'Tank armour is 5% stronger, infantry takes 6% less damage', {'tank_armor': 1.05, 'inf_hurt': .94},
   'Круговая оборона', 'All-round defence', '25 секунд все получают на 30% меньше урона, врагу труднее попасть', 'For 25 seconds infantry and buildings take 30% less damage and are harder to hit', 105,
   [{'kind': 'buff', 't': 25, 'mods': {'inf_hurt': .7, 'bld_hurt': .7, 'hidden': .85}}]),
 ],
 'germany': [
  ('infantry', 'Карл Штайнфельд', 'Karl Steinfeld', 'Пехота стреляет точнее на 8% и бежит быстрее на 5%', 'Infantry shoots 8% better and runs 5% faster', {'inf_acc': 1.08, 'inf_speed': 1.05},
   'Штурмовые группы', 'Assault groups', '20 секунд гранаты сильнее на 40%, пехота быстрее на 25%', 'For 20 seconds grenades are 40% stronger and infantry 25% faster', 95,
   [{'kind': 'buff', 't': 20, 'calm': 1, 'mods': {'gren': 1.4, 'inf_speed': 1.25, 'inf_acc': 1.12}}]),
  ('artillery', 'Отто Вальдорф', 'Otto Waldorf', 'Миномёты сильнее на 20%, артналёт дешевле на 20%', 'Mortars are 20% stronger, artillery strikes cost 20% less', {'mortar': 1.2, 'arty_cost': .8},
   'Тяжёлая батарея', 'Heavy battery', '6 тяжёлых снарядов падают очень точно', '6 heavy shells land very precisely', 105,
   [{'kind': 'shells', 'n': 6, 'spread': 2.6, 'gap': .7, 'dmg': 380, 'r': 8, 'pen': 90, 'delay': 4}]),
  ('tanks', 'Эрих Линдеман', 'Erich Lindemann', 'Пушки танков пробивают на 6% больше, точность выше на 4%', 'Tank guns pierce 6% more and are 4% more accurate', {'tank_pen': 1.06, 'tank_acc': 1.04},
   'Стальной кулак', 'Steel fist', '22 секунды броня танков крепче на 20%, пробитие больше на 12%', 'For 22 seconds tank armour is 20% stronger and guns pierce 12% more', 105,
   [{'kind': 'buff', 't': 22, 'mods': {'tank_armor': 1.2, 'tank_pen': 1.12, 'tank_reload': .88}}]),
  ('air', 'Фридрих Адлерман', 'Friedrich Adlermann', 'Разведка длится на 50% дольше', 'Reconnaissance lasts 50% longer', {'recon_t': 1.5},
   'Пикирующий удар', 'Dive bombing', 'Один самолёт точно кладёт 4 тяжёлые бомбы', 'One plane drops 4 heavy bombs very precisely', 110,
   [{'kind': 'bombs', 'planes': 1, 'n': 4, 'spread': 1.8, 'line': 12, 'gap': .22, 'dmg': 330, 'r': 7.4, 'pen': 85}]),
  ('engineer', 'Герман Фестунг', 'Hermann Festung', 'Постройки крепче на 20%, пушки построек стреляют чаще на 10%', 'Buildings are 20% stronger, their guns fire 10% faster', {'bld_hp': 1.2, 'bld_reload': .9},
   'Срочный ремонт', 'Urgent repair', 'Танки сразу чинятся на 55%', 'Tanks are repaired by 55% at once', 95,
   [{'kind': 'repair', 'k': .55, 'tanks': 1}]),
  ('supply', 'Вильгельм Краузе', 'Wilhelm Krause', 'Отряды и танки готовятся на 18% быстрее', 'Squads and tanks are ready 18% sooner', {'train': 1.18},
   'Резервный полк', 'Reserve regiment', 'К штабу сразу приходят два отряда, +40 топлива', 'Two squads come to the headquarters at once, +40 fuel', 120,
   [{'kind': 'squads', 'ids': ['ger_inf_01', 'ger_inf_07']}, {'kind': 'give', 'res': [0, 0, 40]}]),
  ('recon', 'Юрген Хольц', 'Jurgen Holz', 'Врагу труднее попасть на 8%, обзор больше на 6%', 'We are 8% harder to hit and see 6% further', {'hidden': .92, 'sight': 1.06},
   'Перехват приказов', 'Intercepted orders', '20 секунд видно врагов, их огонь слабее на 20%', 'For 20 seconds enemies are seen and their fire is 20% worse', 105,
   [{'kind': 'see', 't': 20}, {'kind': 'weaken', 't': 20, 'mods': {'inf_acc': .8, 'tank_acc': .8}}]),
  ('defence', 'Пауль Эйзенвальд', 'Paul Eisenwald', 'Броня танков крепче на 4%, постройки дешевле на 12%', 'Tank armour is 4% stronger, buildings cost 12% less', {'tank_armor': 1.04, 'cost_bld': .88},
   'Эластичная оборона', 'Elastic defence', '22 секунды урон по пехоте меньше на 35%, отход быстрее, раненые лечатся', 'For 22 seconds infantry takes 35% less damage, moves faster and heals', 105,
   [{'kind': 'repair', 'k': .2, 'men': 1, 'blds': 1}, {'kind': 'buff', 't': 22, 'mods': {'inf_hurt': .65, 'inf_speed': 1.2}}]),
 ],
}
RU = {'Walter Hayes': 'Уолтер Хейс', 'George Whitlock': 'Джордж Уитлок', 'Raymond Steele': 'Рэймонд Стил', 'Charles Beckett': 'Чарльз Бекетт',
      'Henry Calloway': 'Генри Кэллоуэй', 'Arthur Dunmore': 'Артур Данмор', 'Edward Lockhart': 'Эдвард Локхарт', 'Samuel Thorne': 'Сэмюэл Торн'}
# first one is free; the others open with a rank or are bought
PRICE = [(0, 0, 0), (1, 700, 0), (2, 900, 0), (4, 1300, 0), (3, 1000, 0), (5, 1500, 0), (6, 0, 30), (8, 0, 45)]
gens = []
for a, l in G.items():
    pre = {'ussr': 'ussr', 'usa': 'usa', 'germany': 'ger'}[a]
    for i, g in enumerate(l):
        rk, sv, gd = PRICE[i]
        gens.append({'id': f'{pre}_gen_{i + 1:02d}', 'army': a, 'branch': g[0], 'name': [RU.get(g[1], g[1]), g[2]], 'passive': [g[3], g[4]], 'mods': g[5],
                     'skill': [g[6], g[7]], 'text': [g[8], g[9]], 'cd': g[10], 'do': g[11], 'rank': rk, 'silver': sv, 'gold': gd})
save('generals', gens)

# ---------------------------------------------------------------- shop
# gear: bought once, three worn at a time. shells: used up, one of each kind per battle, two kinds at a time
S = []


def it(cat, id, ru, en, tru, ten, silver=0, gold=0, rank=0, icon='', **k):
    S.append(dict(id=id, cat=cat, name=[ru, en], text=[tru, ten], silver=silver, gold=gold, rank=rank, icon=icon or id, **k))


it('gear', 'optics', 'Просветлённая оптика', 'Coated optics', 'Все видят дальше на 10%', 'Everyone sees 10% further', 600, icon='scope', mods={'sight': 1.10})
it('gear', 'rack', 'Боеукладка', 'Ammunition rack', 'Танки заряжают на 8% быстрее', 'Tanks load 8% faster', 800, icon='ammo', mods={'tank_reload': .92})
it('gear', 'stab', 'Стабилизатор пушки', 'Gun stabiliser', 'На ходу танки стреляют на 35% точнее', 'Tanks shoot 35% better on the move', 900, rank=2, icon='attack', mods={'tank_move': 1.35})
it('gear', 'engine', 'Форсированный мотор', 'Tuned engine', 'Танки быстрее на 10%', 'Tanks drive 10% faster', 750, icon='run', mods={'tank_speed': 1.10})
it('gear', 'plates', 'Навесная броня', 'Bolted armour plates', 'Броня танков крепче на 6%, скорость ниже на 3%', 'Tank armour is 6% stronger, speed 3% lower', 1200, rank=4, icon='shield', mods={'tank_armor': 1.06, 'tank_speed': .97})
it('gear', 'vest', 'Стальные нагрудники', 'Steel breastplates', 'Пехота получает на 10% меньше урона', 'Infantry takes 10% less damage', 850, rank=1, icon='shield', mods={'inf_hurt': .90})
it('gear', 'boots', 'Походные сапоги', 'Marching boots', 'Пехота бежит на 8% быстрее', 'Infantry runs 8% faster', 500, icon='boots', mods={'inf_speed': 1.08})
it('gear', 'kits', 'Индивидуальные аптечки', 'First-aid kits', 'Вне боя раненые понемногу лечатся сами', 'Out of combat the wounded slowly heal themselves', 700, icon='medic', mods={'medkit': 1.5})
it('gear', 'nets', 'Маскировочные сети', 'Camouflage nets', 'Врагу на 7% труднее попасть', 'The enemy hits 7% less often', 0, 25, rank=5, icon='net', mods={'hidden': .93})
it('gear', 'radio', 'Полевые радиостанции', 'Field radios', 'Артналёт готов на 20% раньше, дымовая завеса на 25%', 'Artillery is ready 20% sooner, smoke screen 25%', 950, rank=3, icon='radio', mods={'arty_cd': .8, 'screen_cd': .75})
it('gear', 'tools', 'Инструмент сапёра', 'Engineer tools', 'Стройка идёт на 20% быстрее', 'Building is 20% faster', 550, icon='build', mods={'build': 1.2})
it('gear', 'kitchen', 'Полевая кухня', 'Field kitchen', 'Людей приходит на 6% больше', '6% more men arrive', 0, 20, rank=2, icon='kitchen', mods={'inc_men': 1.06})

it('shells', 'ap', 'Усиленные бронебойные', 'Heavy armour-piercing', 'Танки пробивают на 12% больше брони', 'Tanks pierce 12% more armour', 180, icon='shell_ap', mods={'tank_pen': 1.12})
it('shells', 'apcr', 'Подкалиберные снаряды', 'Sub-calibre shells', 'Танки пробивают на 22% больше, урон больше на 5%', 'Tanks pierce 22% more and hit 5% harder', 0, 4, rank=2, icon='shell_apcr', mods={'tank_pen': 1.22, 'tank_dmg': 1.05})
it('shells', 'he', 'Мощные фугасы', 'High-power explosive', 'Урон танковых снарядов больше на 12%', 'Tank shells do 12% more damage', 200, icon='shell_he', mods={'tank_dmg': 1.12})
it('shells', 'tracer', 'Трассирующие патроны', 'Tracer rounds', 'Пехота стреляет точнее на 10%', 'Infantry shoots 10% better', 140, icon='bullet', mods={'inf_acc': 1.10})
it('shells', 'steel', 'Патроны со стальным сердечником', 'Steel-core rounds', 'Урон пехоты больше на 14%', 'Infantry does 14% more damage', 170, rank=1, icon='bullet2', mods={'inf_dmg': 1.14})
it('shells', 'nades', 'Связки гранат', 'Bundled grenades', 'Гранаты и фаустпатроны сильнее на 20%', 'Grenades and rockets are 20% stronger', 130, icon='grenade', mods={'gren': 1.2, 'at_pen': 1.2})
it('shells', 'stock', 'Большой боекомплект', 'Large ammunition load', 'Бой начинается с запасом: +80 боеприпасов', 'The battle starts with 80 more ammunition', 150, icon='crate', res=[0, 80, 0])
it('shells', 'reserve', 'Резервный артналёт', 'Reserve strike', 'Один артналёт бесплатно и без узла связи', 'One artillery strike free, without a signal post', 220, rank=1, icon='arty', free_arty=1)

# camouflage: two colours over the factory paint, `scale` in metres, `kind` 0 spots 1 stripes 2 angular 3 worn whitewash
it('camo', 'forest', 'Лесной', 'Woodland', 'Зелёные и бурые пятна', 'Green and brown patches', 300, icon='', a=[.115, .150, .060], b=[.165, .110, .062], scale=1.3, kind=0)
it('camo', 'autumn', 'Осенний', 'Autumn', 'Ржавые и охристые полосы', 'Rust and ochre stripes', 350, a=[.29, .165, .055], b=[.135, .080, .040], scale=1.5, kind=1)
it('camo', 'winter', 'Зимний', 'Winter', 'Потёртая побелка', 'Worn whitewash', 350, a=[.66, .68, .69], b=[.50, .52, .53], scale=.8, kind=3)
it('camo', 'desert', 'Пустынный', 'Desert', 'Песок с тёмными пятнами', 'Sand with dark patches', 400, rank=1, a=[.45, .345, .20], b=[.235, .155, .085], scale=1.7, kind=0)
it('camo', 'city', 'Городской', 'Urban', 'Серые изломанные плитки', 'Grey broken blocks', 450, rank=2, a=[.225, .225, .22], b=[.095, .098, .10], scale=1.1, kind=2)
it('camo', 'ambush', 'Засадный', 'Ambush', 'Мелкие пятна, как свет в листве', 'Small dots like light in the leaves', 0, 15, rank=3, a=[.31, .245, .115], b=[.085, .115, .048], scale=.45, kind=0)
it('camo', 'night', 'Ночной', 'Night', 'Почти чёрный с синевой', 'Almost black with a blue tone', 0, 20, rank=4, a=[.032, .038, .050], b=[.060, .068, .082], scale=1.4, kind=1)
it('camo', 'parade', 'Гвардейский', 'Guard', 'Тёмно-зелёный с бронзовым отливом', 'Dark green with a bronze sheen', 0, 60, rank=8, a=[.075, .105, .045], b=[.245, .175, .070], scale=2.2, kind=2)

it('grade', 'film', 'Кинохроника', 'Newsreel', 'Холодные тени, спокойные цвета', 'Cool shadows, calm colours', 250, icon='')
it('grade', 'warm', 'Тёплый вечер', 'Warm evening', 'Больше золотого света', 'More golden light', 250)
it('grade', 'cold', 'Холодный фронт', 'Cold front', 'Синие тени, морозный воздух', 'Blue shadows, frosty air', 250)
it('grade', 'vivid', 'Сочные цвета', 'Vivid colours', 'Яркая и контрастная картинка', 'A bright and contrasty picture', 300)
it('grade', 'sepia', 'Старая фотография', 'Old photograph', 'Коричневый тон военных альбомов', 'The brown tone of wartime albums', 0, 10)
it('grade', 'bw', 'Чёрно-белое кино', 'Black and white', 'Как в фильме тех лет', 'Like a film of those years', 0, 12)
save('shop', S)

# ---------------------------------------------------------------- campaign: one mission on each map, in the order of the war
M = []


def ms(id, map, side, armies, year, ru, en, tru, ten, goal, start, foe, lvl, silver, gold, xp, **k):
    M.append(dict(id=id, map=map, side=side, armies=armies, year=year, name=[ru, en], text=[tru, ten], goal=dict(goal, side=side), start=start, foe=foe, level=lvl, silver=silver, gold=gold, xp=xp, **k))


R, U, W = 'ussr_', 'usa_', 'ger_'
I = lambda p, s: [p + ('tank_' if x[0] == 't' else 'inf_') + x[1:] for x in s.split()]
ms('m01', 'map_02', 0, ['ussr', 'germany'], 1941, 'Крепость', 'The fortress', 'Июнь 1941 года, Брест. Гарнизон окружён в старых казармах. Продержитесь 8 минут, пока соседи отходят за реку.', 'June 1941, Brest. The garrison is surrounded in the old barracks. Hold out for 8 minutes while the neighbours cross the river.',
   {'kind': 'hold', 't': 480}, I(R, 'i01 i01 i03 i05 i07 t01'), I(W, 'i01 i01 i03 i05 t02'), 0, 350, 5, 220, owner={'A': 0, 'B': 0})
ms('m02', 'map_03', 0, ['ussr', 'germany'], 1941, 'Снег под Москвой', 'Snow near Moscow', 'Декабрь 1941 года. Мороз, моторы врага не заводятся. Возьмите все три точки и удержите их две минуты.', 'December 1941. Frost, the engines of the enemy will not start. Take all three points and keep them for two minutes.',
   {'kind': 'take', 'n': 3, 't': 120}, I(R, 'i01 i01 i02 i03 i05 t04'), I(W, 'i01 i01 i03 i05 t02'), 0, 400, 5, 260, owner={'A': 1, 'B': 1, 'C': 1}, foe_mods={'tank_speed': .85, 'tank_reload': 1.1},
   guards={'A': I(W, 'i03'), 'B': I(W, 'i01 i03'), 'C': I(W, 'i01')})
ms('m03', 'map_05', 0, ['usa', 'germany'], 1942, 'Пески', 'The sands', 'Осень 1942 года, пустыня у Эль-Аламейна. Местность открытая, решают танки и пушки. Истощите резервы врага.', 'Autumn 1942, the desert at El Alamein. The ground is open, tanks and guns decide. Drain the reserves of the enemy.',
   {'kind': 'tickets'}, I(U, 'i01 i01 i03 i05 t01 t03'), I(W, 'i01 i01 i03 i05 t03 t01'), 0, 450, 6, 300, tickets=[400, 320])
ms('m04', 'map_04', 0, ['ussr', 'germany'], 1942, 'Город на Волге', 'City on the Volga', 'Ноябрь 1942 года, Сталинград. Бой идёт за каждый дом. Удерживайте площадь в центре 5 минут.', 'November 1942, Stalingrad. The fight is for every house. Hold the square in the centre for 5 minutes in all.',
   {'kind': 'point', 'id': 'B', 't': 300}, I(R, 'i01 i02 i02 i03 i04 i05 t04'), I(W, 'i01 i02 i03 i01 i05 t03'), 1, 550, 8, 380)
ms('m05', 'map_06', 0, ['ussr', 'germany'], 1943, 'Танковое поле', 'The tank field', 'Июль 1943 года, Прохоровка. Навстречу идут тяжёлые танки. Сбейте их напор и истощите резервы.', 'July 1943, Prokhorovka. Heavy tanks are coming. Break their attack and drain their reserves.',
   {'kind': 'tickets'}, I(R, 'i01 i01 i03 i07 i05 t04 t04'), I(W, 'i01 i01 i03 i05 t04'), 1, 650, 8, 450, res=[[200, 60, 140], [0, 0, 0]], tickets=[420, 380])
ms('m06', 'map_07', 0, ['usa', 'germany'], 1944, 'Высадка', 'The landing', 'Июнь 1944 года, Нормандия. Пехота выходит из воды под огонь дотов. Возьмите все три точки и удержите их две минуты.', 'June 1944, Normandy. Infantry leaves the water under the fire of pillboxes. Take all three points and keep them for two minutes.',
   {'kind': 'take', 'n': 3, 't': 120}, I(U, 'i01 i01 i02 i03 i05 i07 t04'), I(W, 'i01 i03 i03 i05 t03'), 1, 750, 10, 520, owner={'A': 1, 'B': 1, 'C': 1}, res=[[200, 60, 60], [0, 0, 0]], tickets=[460, 400],
   guards={'A': ['bunker'] + I(W, 'i01'), 'B': I(W, 'i03 i01'), 'C': ['bunker'] + I(W, 'i03')})
ms('m07', 'map_08', 0, ['ussr', 'germany'], 1944, 'Через болота', 'Through the swamps', 'Июнь 1944 года, Беларусь. Дороги только по гатям. Прорвитесь и уничтожьте штаб врага.', 'June 1944, Belarus. The only roads are made of logs. Break through and destroy the enemy headquarters.',
   {'kind': 'hq'}, I(R, 'i01 i01 i02 i03 i05 t05 t05'), I(W, 'i01 i01 i03 i07 i05 t04'), 1, 850, 10, 600, res=[[150, 60, 100], [0, 0, 0]])
ms('m08', 'map_01', 0, ['usa', 'germany'], 1944, 'Порт у пролива', 'The port on the Channel', 'Осень 1944 года, Дюнкерк. Гарнизон заперт у моря и не сдаётся. Удерживайте посёлок 6 минут.', 'Autumn 1944, Dunkirk. The garrison is locked in at the sea and does not surrender. Hold the village for 6 minutes in all.',
   {'kind': 'point', 'id': 'C', 't': 360}, I(U, 'i01 i01 i03 i05 i06 t05 t08'), I(W, 'i01 i01 i03 i06 i05 t08 t03'), 1, 950, 12, 680)
ms('m09', 'map_09', 0, ['usa', 'germany'], 1944, 'Ёлки и броня', 'Firs and armour', 'Декабрь 1944 года, Бастонь. Туман, авиации нет, кольцо сжимается. Продержитесь 11 минут.', 'December 1944, Bastogne. Fog, no planes, the ring is closing. Hold out for 11 minutes.',
   {'kind': 'hold', 't': 660}, I(U, 'i01 i01 i03 i05 i07 i08 t08 t05'), I(W, 'i01 i01 i02 i03 i05 t05 t08'), 2, 1100, 15, 800, owner={'B': 0}, tickets=[400, 460])
ms('m10', 'map_10', 0, ['ussr', 'germany'], 1945, 'Последний рубеж', 'The last line', 'Апрель 1945 года, Берлин. Последние кварталы у канала. Уничтожьте штаб врага и закончите войну.', 'April 1945, Berlin. The last blocks at the canal. Destroy the enemy headquarters and end the war.',
   {'kind': 'hq'}, I(R, 'i01 i02 i02 i03 i05 i07 t05 t08'), I(W, 'i01 i02 i03 i07 i05 t05 t10'), 2, 1500, 25, 1200, res=[[200, 80, 120], [100, 40, 60]])

# what could already be used in each year (ART_MASTER_PROMPT, tables 4 and 5)
YEARS = {
 'ussr': [1939, 1937, 1942, 1941, 1944, 1940, 1940, 1944, 1943, 1944],
 'usa': [1942, 1944, 1942, 1942, 1944, 1944, 1945, 1943, 1944, 1944],
 'germany': [1941, 1939, 1942, 1943, 1944, 1942, 1944, 1943, 1944, 1944]}
PRE = {'ussr': 'ussr', 'usa': 'usa', 'germany': 'ger'}
for m in M:
    m['allow'] = []
    for i, a in enumerate(m['armies']):
        al = [f'{PRE[a]}_inf_{k + 1:02d}' for k in range(10)] + [f'{PRE[a]}_tank_{k + 1:02d}' for k in range(10) if YEARS[a][k] <= m['year']]
        for u in m['start' if i == 0 else 'foe']:
            assert u in al, (m['id'], u)
        assert i == 0 or all(u in al + ['bunker'] for g in m.get('guards', {}).values() for u in g), m['id']
        m['allow'].append(al + ['hq', 'ammo', 'fuel', 'barracks', 'shop', 'hospital', 'comms', 'bunker', 'gun', 'aa'])
save('missions', M)
