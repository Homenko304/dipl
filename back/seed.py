import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func
from app.shared.models import User, UserRole, Topic, TopicStatus, Scheme, Term, Presentation
from app.features.auth.service import hash_password

# Minimal valid PDF (1-page, blank)
MINIMAL_PDF = (
    b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
    b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R>>endobj\n"
    b"xref\n0 4\n0000000000 65535 f\n0000000009 00000 n\n"
    b"0000000058 00000 n\n0000000115 00000 n\n"
    b"trailer<</Size 4/Root 1 0 R>>\nstartxref\n190\n%%EOF\n"
)


async def seed_admin(session: AsyncSession):
    result = await session.execute(select(User).where(User.role == UserRole.admin))
    existing = result.scalar_one_or_none()
    if existing:
        print(f"[seed] Admin already exists: {existing.email}")
        return existing
    email = os.environ.get("ADMIN_EMAIL", "admin@homa.ua")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    user = User(email=email, password_hash=hash_password(password), role=UserRole.admin)
    session.add(user)
    await session.flush()
    print(f"[seed] Admin created: {email} / {password}")
    return user


async def seed_teacher(session: AsyncSession):
    result = await session.execute(select(User).where(User.role == UserRole.teacher))
    existing = result.scalar_one_or_none()
    if existing:
        print(f"[seed] Teacher already exists: {existing.email}")
        return existing
    user = User(email="teacher@homa.ua", password_hash=hash_password("teacher123"), role=UserRole.teacher)
    session.add(user)
    await session.flush()
    print("[seed] Teacher created: teacher@homa.ua / teacher123")
    return user


async def seed_cadet(session: AsyncSession):
    result = await session.execute(select(User).where(User.email == "cadet@homa.ua"))
    existing = result.scalar_one_or_none()
    if existing:
        print(f"[seed] Cadet already exists: {existing.email}")
        return existing
    user = User(email="cadet@homa.ua", password_hash=hash_password("cadet123"), role=UserRole.student)
    session.add(user)
    await session.flush()
    print("[seed] Cadet created: cadet@homa.ua / cadet123")
    return user


async def seed_topics(session: AsyncSession, admin: User):
    result = await session.execute(select(func.count()).select_from(Topic))
    count = result.scalar()
    if count > 0:
        print(f"[seed] Topics already seeded ({count}), skipping")
        return

    topics_data = [
        {
            "title": "Тактика малих підрозділів",
            "description": (
                "Основи бойових дій відділення та взводу. "
                "Побудова бойових порядків, способи пересування, "
                "атака та оборона на рівні малих підрозділів."
            ),
            "category": "Тактика",
            "schemes": [
                {
                    "title": "Бойовий порядок відділення в наступі",
                    "description": "Розгортання відділення для атаки",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cmd", "x": 400, "y": 50,  "label": "Командир відділення", "type": "command_post", "description": "Управляє діями відділення, визначає завдання групам", "color": None},
                            {"id": "mg",  "x": 150, "y": 200, "label": "Кулеметна група",     "type": "infantry",     "description": "Забезпечує вогневу підтримку. Займає позицію для прикриття маневру", "color": None},
                            {"id": "ag",  "x": 400, "y": 200, "label": "Штурмова група",      "type": "infantry",     "description": "Безпосередньо штурмує об'єкт під прикриттям вогневої групи", "color": None},
                            {"id": "sg",  "x": 650, "y": 200, "label": "Група забезпечення",  "type": "infantry",     "description": "Прикриває фланги та тил, запобігає охопленню", "color": None},
                            {"id": "obj", "x": 400, "y": 380, "label": "Об'єкт атаки",        "type": "strongpoint",  "description": "Позиція противника, яку необхідно захопити або знищити", "color": None},
                            {"id": "atk", "x": 400, "y": 290, "label": "Атака",               "type": "action",       "description": "Стрімкий рух до об'єкта під прикриттям вогню кулеметної групи", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cmd", "target": "mg",  "label": "керує"},
                            {"id": "e2", "source": "cmd", "target": "ag",  "label": "керує"},
                            {"id": "e3", "source": "cmd", "target": "sg",  "label": "керує"},
                            {"id": "e4", "source": "mg",  "target": "atk", "label": "прикриває"},
                            {"id": "e5", "source": "ag",  "target": "atk", "label": "виконує"},
                            {"id": "e6", "source": "atk", "target": "obj", "label": None},
                        ],
                    },
                },
                {
                    "title": "Порядок пересування в колоні",
                    "description": "Марш відділення на місцевості",
                    "nodes_data": {
                        "nodes": [
                            {"id": "scr",  "x": 300, "y": 50,  "label": "Дозорний",     "type": "reconnaissance", "description": "Висувається на 50–100м попереду. Попереджає про небезпеку", "color": None},
                            {"id": "cmd",  "x": 300, "y": 170, "label": "Командир",      "type": "command_post",   "description": "Рухається за дозорним. Управляє відділенням", "color": None},
                            {"id": "main", "x": 300, "y": 290, "label": "Основні сили", "type": "infantry",       "description": "Рухаються в колоні з інтервалом 5–10м між бійцями", "color": None},
                            {"id": "rr",   "x": 300, "y": 410, "label": "Тиловий дозор","type": "infantry",       "description": "Прикриває тил колони від раптового нападу", "color": None},
                            {"id": "route","x": 600, "y": 230, "label": "Маршрут руху", "type": "area",           "description": "Обирається з урахуванням укриттів та уникнення відкритих ділянок", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "scr",  "target": "cmd",   "label": "50-100м"},
                            {"id": "e2", "source": "cmd",  "target": "main",  "label": None},
                            {"id": "e3", "source": "main", "target": "rr",    "label": None},
                            {"id": "e4", "source": "main", "target": "route", "label": "рухається"},
                        ],
                    },
                },
                {
                    "title": "Оборона взводного опорного пункту",
                    "description": "Організація системи вогню в обороні",
                    "nodes_data": {
                        "nodes": [
                            {"id": "kp",   "x": 400, "y": 50,  "label": "КП взводу",           "type": "command_post",   "description": "Командний пункт взводного командира", "color": None},
                            {"id": "pos1", "x": 150, "y": 200, "label": "1 відділення",         "type": "strongpoint",    "description": "Займає позицію на лівому фланзі", "color": None},
                            {"id": "pos2", "x": 400, "y": 200, "label": "2 відділення",         "type": "strongpoint",    "description": "Займає центральну позицію", "color": None},
                            {"id": "pos3", "x": 650, "y": 200, "label": "3 відділення",         "type": "strongpoint",    "description": "Займає позицію на правому фланзі", "color": None},
                            {"id": "mg",   "x": 270, "y": 330, "label": "Кулемет ПКМ",         "type": "fire_position",  "description": "Прикриває підходи перед фронтом і лівим флангом", "color": None},
                            {"id": "ag",   "x": 530, "y": 330, "label": "РПГ-7",               "type": "fire_position",  "description": "Перекриває танконебезпечний напрямок", "color": None},
                            {"id": "mine", "x": 400, "y": 430, "label": "Мінне поле",          "type": "minefield",      "description": "Встановлюється перед переднім краєм для затримки атаки", "color": None},
                            {"id": "wire", "x": 400, "y": 510, "label": "Загородження",        "type": "obstacle",       "description": "Колючий дріт та протитанкові рови", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "kp",   "target": "pos1", "label": "управляє"},
                            {"id": "e2", "source": "kp",   "target": "pos2", "label": "управляє"},
                            {"id": "e3", "source": "kp",   "target": "pos3", "label": "управляє"},
                            {"id": "e4", "source": "pos1", "target": "mg",   "label": "прикриває"},
                            {"id": "e5", "source": "pos3", "target": "ag",   "label": "прикриває"},
                            {"id": "e6", "source": "mg",   "target": "mine", "label": None},
                            {"id": "e7", "source": "ag",   "target": "mine", "label": None},
                            {"id": "e8", "source": "mine", "target": "wire", "label": None},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Атака", "definition": "Стрімкий наступ підрозділу з метою знищення або захоплення противника та оволодіння об'єктом."},
                {"title": "Обхід", "definition": "Маневр для виходу у фланг або тил противника з метою його знищення або відрізання від відступу."},
                {"title": "Охоплення", "definition": "Маневр підрозділу для виходу на фланг противника з одночасним ударом з фронту."},
                {"title": "Бойовий порядок", "definition": "Розташування підрозділів і вогневих засобів для виконання бойового завдання."},
                {"title": "Дозорний", "definition": "Боєць, який висувається попереду основних сил для ведення розвідки та попередження про небезпеку."},
                {"title": "Опорний пункт", "definition": "Ділянка місцевості, підготовлена до кругової оборони, з системою вогню, загороджень та фортифікаційних споруд."},
                {"title": "Засідка", "definition": "Форма бойових дій, при якій підрозділ у прихованому положенні несподівано атакує противника на заздалегідь обраному рубежі."},
            ],
        },
        {
            "title": "Тактична медицина (ТССС)",
            "description": (
                "Надання першої медичної допомоги в бойових умовах. "
                "Протокол MARCH, зупинка кровотечі, евакуація поранених. "
                "Базується на стандарті Tactical Combat Casualty Care."
            ),
            "category": "Медицина",
            "schemes": [
                {
                    "title": "Алгоритм MARCH",
                    "description": "Послідовність дій при наданні допомоги пораненому",
                    "nodes_data": {
                        "nodes": [
                            {"id": "m",    "x": 300, "y": 50,  "label": "M — Масивна кровотеча", "type": "action", "description": "Зупинити масивну кровотечу: накласти турнікет вище рани на 5–7 см", "color": None},
                            {"id": "a",    "x": 300, "y": 160, "label": "A — Дихальні шляхи",    "type": "action", "description": "Забезпечити прохідність дихальних шляхів: назофарингеальний повітровід", "color": None},
                            {"id": "r",    "x": 300, "y": 270, "label": "R — Дихання",            "type": "action", "description": "Оцінити дихання. При пневмотораксі — декомпресійна голка", "color": None},
                            {"id": "c",    "x": 300, "y": 380, "label": "C — Кровообіг",          "type": "action", "description": "Внутрішньовенний доступ, інфузійна терапія", "color": None},
                            {"id": "h",    "x": 300, "y": 490, "label": "H — Гіпотермія",        "type": "action", "description": "Запобігти переохолодженню: ізотермічне покривало", "color": None},
                            {"id": "med",  "x": 100, "y": 270, "label": "Медичний пункт",        "type": "medical","description": "Пункт надання кваліфікованої медичної допомоги", "color": None},
                            {"id": "evac", "x": 600, "y": 270, "label": "Евакуація",             "type": "area",   "description": "Евакуювати пораненого до медичного пункту після стабілізації", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "m",   "target": "a",    "label": None},
                            {"id": "e2", "source": "a",   "target": "r",    "label": None},
                            {"id": "e3", "source": "r",   "target": "c",    "label": None},
                            {"id": "e4", "source": "c",   "target": "h",    "label": None},
                            {"id": "e5", "source": "h",   "target": "evac", "label": "після стабілізації"},
                            {"id": "e6", "source": "evac","target": "med",  "label": "до"},
                        ],
                    },
                },
                {
                    "title": "Евакуація під вогнем",
                    "description": "Порядок дій при евакуації пораненого з зони ураження",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cas",  "x": 300, "y": 50,  "label": "Поранений",           "type": "unit",          "description": "Боєць, що отримав поранення в зоні вогню противника", "color": None},
                            {"id": "fire", "x": 550, "y": 50,  "label": "Зона вогню",          "type": "fire_position", "description": "Район де ведеться вогонь противника. Не можна зупинятись", "color": None},
                            {"id": "drag", "x": 300, "y": 200, "label": "Витягування",         "type": "action",        "description": "Витягнути пораненого з-під вогню за ременний підхват або SKEDCO", "color": None},
                            {"id": "ccp",  "x": 150, "y": 350, "label": "Збірний пункт",       "type": "assembly_area", "description": "Місце збору поранених за укриттям. Надання першої допомоги", "color": None},
                            {"id": "med",  "x": 150, "y": 480, "label": "Медичний пункт",      "type": "medical",       "description": "БМП або точка евакуації де є медик або фельдшер", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cas",  "target": "drag", "label": None},
                            {"id": "e2", "source": "fire", "target": "drag", "label": "під вогнем"},
                            {"id": "e3", "source": "drag", "target": "ccp",  "label": "витягнути"},
                            {"id": "e4", "source": "ccp",  "target": "med",  "label": "евакуація"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Турнікет", "definition": "Пристрій для зупинки кровотечі шляхом здавлення кінцівки. Накладається вище рани на 5–7 см з фіксацією часу накладання."},
                {"title": "Пневмоторакс", "definition": "Накопичення повітря в плевральній порожнині, що призводить до колапсу легені. Потребує декомпресії голкою."},
                {"title": "Геморагічний шок", "definition": "Критичний стан внаслідок масивної крововтрати. Ознаки: блідість, холодний піт, слабкий пульс, порушення свідомості."},
                {"title": "MARCH", "definition": "Алгоритм надання тактичної медичної допомоги: Massive bleeding, Airway, Respiration, Circulation, Hypothermia."},
                {"title": "Евакуація поранених", "definition": "Організований вивіз поранених з поля бою до медичного пункту. Поділяється на само- та взаємодопомогу, евакуацію під вогнем і в укритті."},
                {"title": "Назофарингеальний повітровід", "definition": "Медичний пристрій для забезпечення прохідності верхніх дихальних шляхів у непритомного пораненого."},
                {"title": "Гемостатик", "definition": "Кровоспинний препарат (QuikClot, Celox) що застосовується при масивних кровотечах, які не зупиняються турнікетом."},
            ],
        },
        {
            "title": "Вогнева підготовка",
            "description": (
                "Основи влучної стрільби, вибір та обладнання вогневих позицій, "
                "управління вогнем підрозділу. Техніка стрільби з різних положень."
            ),
            "category": "Вогнева підготовка",
            "schemes": [
                {
                    "title": "Вибір та обладнання вогневої позиції",
                    "description": "Критерії та порядок дій при зайнятті позиції",
                    "nodes_data": {
                        "nodes": [
                            {"id": "pos",   "x": 300, "y": 50,  "label": "Вогнева позиція",  "type": "fire_position", "description": "Місце, з якого ведеться вогонь. Обирається з урахуванням маскування та укриття", "color": None},
                            {"id": "sec",   "x": 100, "y": 200, "label": "Сектор обстрілу", "type": "area",          "description": "Зона відповідальності стрільця. Визначається від одного орієнтира до іншого", "color": None},
                            {"id": "cover", "x": 300, "y": 200, "label": "Укриття",         "type": "strongpoint",   "description": "Захист від вогню противника. Природне або штучне", "color": None},
                            {"id": "mask",  "x": 500, "y": 200, "label": "Маскування",      "type": "position",      "description": "Приховування позиції від спостереження", "color": None},
                            {"id": "fire",  "x": 300, "y": 350, "label": "Відкриття вогню", "type": "action",        "description": "Вогонь відкривається за командою або самостійно при появі цілі", "color": None},
                            {"id": "change","x": 550, "y": 350, "label": "Зміна позиції",   "type": "action",        "description": "Після 2–3 пострілів змінити позицію для запобігання виявленню", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "pos",   "target": "sec",    "label": "визначає"},
                            {"id": "e2", "source": "pos",   "target": "cover",  "label": "забезпечує"},
                            {"id": "e3", "source": "pos",   "target": "mask",   "label": "вимагає"},
                            {"id": "e4", "source": "sec",   "target": "fire",   "label": None},
                            {"id": "e5", "source": "fire",  "target": "change", "label": "після пострілів"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Вогнева позиція", "definition": "Місце на місцевості, зайняте або підготовлене для ведення вогню. Забезпечує укриття, маскування та необхідний сектор обстрілу."},
                {"title": "Сектор обстрілу", "definition": "Ділянка місцевості, яку стрілець зобов'язаний прострілювати. Обмежується двома орієнтирами."},
                {"title": "Орієнтир", "definition": "Добре помітний місцевий предмет або елемент рельєфу, що використовується для визначення місця розташування та цілевказання."},
                {"title": "Відсічний вогонь", "definition": "Зосереджений вогонь підрозділу по групі цілей або рубежу для зупинки атаки противника."},
                {"title": "Цілевказання", "definition": "Вказівка спостерігачем чи командиром місця розташування цілі для виведення зброї на ціль."},
                {"title": "Кучність стрільби", "definition": "Ступінь зближення куль при стрільбі в однакових умовах. Характеризується розміром розсіювання."},
                {"title": "Балістика", "definition": "Наука про рух кулі. Зовнішня балістика вивчає траєкторію польоту кулі після виходу з каналу ствола."},
            ],
        },
        {
            "title": "Топографія та орієнтування",
            "description": (
                "Читання топографічних карт, визначення координат, "
                "орієнтування на місцевості за картою та компасом. "
                "Визначення азимутів, цілевказання по карті."
            ),
            "category": "Топографія",
            "schemes": [
                {
                    "title": "Орієнтування на місцевості",
                    "description": "Порядок визначення свого місця розташування",
                    "nodes_data": {
                        "nodes": [
                            {"id": "map",    "x": 100, "y": 150, "label": "Карта",                "type": "position",   "description": "Топографічна карта масштабу 1:50000 або 1:100000", "color": None},
                            {"id": "comp",   "x": 100, "y": 300, "label": "Компас",               "type": "position",   "description": "Визначення сторін світу та азимутів", "color": None},
                            {"id": "orient", "x": 350, "y": 100, "label": "Орієнтування карти",  "type": "action",     "description": "Розташувати карту так, щоб напрямок північ-південь збігався з дійсним меридіаном", "color": None},
                            {"id": "obj",    "x": 350, "y": 230, "label": "Визначення орієнтирів","type": "action",     "description": "Знайти на місцевості 2–3 чітких орієнтири і відповідні точки на карті", "color": None},
                            {"id": "loc",    "x": 350, "y": 360, "label": "Визначення місця",     "type": "action",     "description": "Засічка по двох орієнтирах або за характерними елементами рельєфу", "color": None},
                            {"id": "coord",  "x": 600, "y": 230, "label": "Координати",           "type": "area",       "description": "Запис координат у форматі сітки карти для передачі по радіо", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "map",   "target": "orient", "label": None},
                            {"id": "e2", "source": "comp",  "target": "orient", "label": None},
                            {"id": "e3", "source": "orient","target": "obj",    "label": None},
                            {"id": "e4", "source": "obj",   "target": "loc",    "label": None},
                            {"id": "e5", "source": "loc",   "target": "coord",  "label": "результат"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Азимут", "definition": "Горизонтальний кут між напрямком на північ і напрямком на об'єкт, відрахований за годинниковою стрілкою від 0° до 360°."},
                {"title": "Координати", "definition": "Числові величини, що визначають положення точки на карті або місцевості в прийнятій системі координат."},
                {"title": "Топографічна карта", "definition": "Карта, що детально зображує місцевість з усіма її елементами: рельєфом, гідрографією, рослинністю, населеними пунктами."},
                {"title": "Рельєф", "definition": "Сукупність нерівностей земної поверхні. На картах зображується горизонталями — лініями однакової висоти."},
                {"title": "Засічка", "definition": "Спосіб визначення місця розташування шляхом виміру азимутів на два або більше відомих орієнтири з подальшим перетином ліній на карті."},
                {"title": "Масштаб карти", "definition": "Відношення відстані на карті до відповідної відстані на місцевості. Карти 1:50000 означає 1 см = 500 м."},
            ],
        },
    ]

    for td in topics_data:
        topic = Topic(
            title=td["title"],
            description=td["description"],
            category=td["category"],
            created_by_id=admin.id,
        )
        session.add(topic)
        await session.flush()

        for sd in td.get("schemes", []):
            scheme = Scheme(
                topic_id=topic.id,
                title=sd["title"],
                description=sd["description"],
                nodes_data=sd["nodes_data"],
            )
            session.add(scheme)

        for td_term in td.get("terms", []):
            term = Term(
                title=td_term["title"],
                definition=td_term["definition"],
                topic_id=topic.id,
            )
            session.add(term)

        print(f"[seed] Topic: {topic.title}")

    print(f"[seed] {len(topics_data)} base topics seeded")


async def seed_extra_topics(session: AsyncSession, admin: User):
    """14 additional topics across all military disciplines."""
    result = await session.execute(select(func.count()).select_from(Topic))
    count = result.scalar()
    if count >= 5:
        print(f"[seed] Extra topics already seeded ({count} total), skipping")
        return

    extra_data = [
        {
            "title": "РХБЗ — Радіаційний, хімічний та біологічний захист",
            "description": (
                "Захист особового складу від зброї масового ураження. "
                "Використання індивідуальних засобів захисту, дозиметрія, "
                "дегазація та дезактивація. Дії у зонах зараження."
            ),
            "category": "РХБЗ",
            "schemes": [
                {
                    "title": "Структура РХБЗ підрозділу",
                    "description": "Система захисту підрозділу від РХБ ураження",
                    "nodes_data": {
                        "nodes": [
                            {"id": "kp",   "x": 400, "y": 50,  "label": "КП",                    "type": "command_post",   "description": "Командний пункт координує дії при РХБ загрозі", "color": None},
                            {"id": "sp",   "x": 150, "y": 200, "label": "Пост спостереження",    "type": "observation_post","description": "Веде розвідку РХБ обстановки, виявляє зараження", "color": None},
                            {"id": "izz",  "x": 400, "y": 200, "label": "Індивід. засоби захисту","type": "unit",           "description": "ЗМ-4, ГП-7, ОЗК. Одягання за сигналом Хімічна тривога", "color": None},
                            {"id": "degaz","x": 650, "y": 200, "label": "Дегазація",              "type": "action",         "description": "Нейтралізація ОР на техніці, зброї та обладнанні спеціальними розчинами", "color": None},
                            {"id": "zone", "x": 400, "y": 380, "label": "Зона зараження",        "type": "area",           "description": "Район де перевищено допустимі норми радіації або ОР", "color": None},
                            {"id": "med",  "x": 150, "y": 380, "label": "Медична допомога",      "type": "medical",        "description": "Антидоти (атропін, промедол), дезактивація шкіри", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "kp",   "target": "sp",   "label": "наказує"},
                            {"id": "e2", "source": "sp",   "target": "kp",   "label": "доповідає"},
                            {"id": "e3", "source": "kp",   "target": "izz",  "label": "команда ХТ"},
                            {"id": "e4", "source": "izz",  "target": "degaz","label": "після виходу"},
                            {"id": "e5", "source": "zone", "target": "med",  "label": "ураження"},
                            {"id": "e6", "source": "degaz","target": "zone", "label": "очищення"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "ОР (Отруйні речовини)", "definition": "Хімічні сполуки, що застосовуються для ураження живої сили противника. За дією поділяються на нервово-паралітичні, шкірно-наривні, загальноотруйні."},
                {"title": "Дозиметрія", "definition": "Вимірювання дози іонізуючого випромінювання. Прилади: ДП-5В (гамма-розвідка), ДП-22В (індивідуальний дозиметр)."},
                {"title": "Дегазація", "definition": "Знезараження об'єктів шляхом нейтралізації або видалення ОР. Використовуються дегазуючі розчини."},
                {"title": "Дезактивація", "definition": "Видалення радіоактивного забруднення з поверхонь об'єктів, техніки, одягу та шкіри."},
                {"title": "ЗМ-4", "definition": "Загальновійськова маска протигаз. Захищає органи дихання, зір та обличчя від ОР, РР та БА."},
                {"title": "ОЗК (Захисний костюм)", "definition": "Загальновійськовий захисний костюм. Застосовується при подоланні зон зараження і виконанні дегазаційних робіт."},
                {"title": "Хімічна тривога", "definition": "Сигнал оповіщення про хімічне зараження. Подається голосом, сиреною або стуком по металевих предметах."},
            ],
        },
        {
            "title": "Інженерна підготовка",
            "description": (
                "Фортифікація, обладнання позицій, маскування. "
                "Мінна та вибухова справа. Долання загороджень. "
                "Будівництво польових укриттів та оборонних споруд."
            ),
            "category": "Інженерна підготовка",
            "schemes": [
                {
                    "title": "Система інженерних загороджень",
                    "description": "Комплекс загороджень перед переднім краєм оборони",
                    "nodes_data": {
                        "nodes": [
                            {"id": "pe",   "x": 400, "y": 50,  "label": "Передній край",         "type": "strongpoint",  "description": "Лінія оборони де розташовані вогневі позиції", "color": None},
                            {"id": "mine1","x": 150, "y": 200, "label": "ПТМ — протитанкові міни","type": "minefield",    "description": "Встановлюються на танконебезпечних напрямках на глибину 100-200м", "color": None},
                            {"id": "mine2","x": 400, "y": 200, "label": "ПП міни",               "type": "minefield",    "description": "Протипіхотні міни перед дротяним загородженням", "color": None},
                            {"id": "wire", "x": 650, "y": 200, "label": "Дротяне загородження",  "type": "obstacle",     "description": "Колючий або спіральний дріт. Затримує піхоту і відкриває під вогонь", "color": None},
                            {"id": "ditch","x": 400, "y": 350, "label": "Протитанковий рів",     "type": "obstacle",     "description": "Глибина 2.5м, ширина 4м. Не долається танком без обладнання", "color": None},
                            {"id": "eng",  "x": 150, "y": 350, "label": "Інженерні підрозділи",  "type": "engineering",  "description": "Встановлюють і обслуговують систему загороджень", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "pe",   "target": "mine1","label": "перед"},
                            {"id": "e2", "source": "pe",   "target": "mine2","label": "перед"},
                            {"id": "e3", "source": "pe",   "target": "wire", "label": "перед"},
                            {"id": "e4", "source": "mine1","target": "ditch","label": "до"},
                            {"id": "e5", "source": "eng",  "target": "mine1","label": "встановлює"},
                            {"id": "e6", "source": "eng",  "target": "mine2","label": "встановлює"},
                        ],
                    },
                },
                {
                    "title": "Обладнання одиночного окопу",
                    "description": "Послідовність рекогноситування та відрийки позиції",
                    "nodes_data": {
                        "nodes": [
                            {"id": "site", "x": 300, "y": 50,  "label": "Вибір місця",           "type": "action",       "description": "Позиція обирається з врахуванням: сектор обстрілу, маскування, укриття", "color": None},
                            {"id": "dig",  "x": 300, "y": 180, "label": "Відривка окопу",        "type": "action",       "description": "Глибина 110 см, ширина 60 см. Земля кидається вперед для бруствера", "color": None},
                            {"id": "brust","x": 100, "y": 310, "label": "Бруствер",              "type": "strongpoint",  "description": "Земляна насипка висотою 30-40 см для захисту і упору зброї", "color": None},
                            {"id": "mask", "x": 500, "y": 310, "label": "Маскування",            "type": "action",       "description": "Дернина, гілки, маскувальна сітка. Не виділяється на місцевості", "color": None},
                            {"id": "fp",   "x": 300, "y": 430, "label": "Готова позиція",        "type": "fire_position","description": "Підготовлена вогнева позиція з сектором обстрілу і укриттям", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "site","target": "dig",  "label": None},
                            {"id": "e2", "source": "dig", "target": "brust","label": "земля"},
                            {"id": "e3", "source": "dig", "target": "mask", "label": None},
                            {"id": "e4", "source": "brust","target": "fp",  "label": None},
                            {"id": "e5", "source": "mask", "target": "fp",  "label": None},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Фортифікація", "definition": "Мистецтво зміцнення місцевості для захисту військ. Включає відрийку окопів, будівництво бліндажів та споруд."},
                {"title": "Бруствер", "definition": "Земляна насипка перед окопом, яка захищає від куль та осколків і служить упором для зброї."},
                {"title": "Бліндаж", "definition": "Перекрите захисне укриття для особового складу. Витримує осколки і легкі снаряди."},
                {"title": "Маскувальна сітка", "definition": "Спеціальне покриття для приховування техніки, позицій та особового складу від повітряного і наземного спостереження."},
                {"title": "МОН-50", "definition": "Протипіхотна осколкова міна направленої дії. Уражає ціль на відстані до 50м у секторі 54°."},
                {"title": "Розмінування", "definition": "Виявлення та знезараження мін і вибухових пристроїв. Виконується інженерними підрозділами або сапером."},
                {"title": "Загородження", "definition": "Фізичні або вибухові перешкоди, що уповільнюють або зупиняють пересування противника."},
                {"title": "Підривник", "definition": "Пристрій для ініціювання вибухівки. Буває механічним, електричним або хімічним."},
            ],
        },
        {
            "title": "Бронетанкова підготовка",
            "description": (
                "Дії механізованих і танкових підрозділів в бою. "
                "Тактика бронегруп, взаємодія піхоти з бронетехнікою, "
                "протитанкова оборона. Вразливі місця техніки."
            ),
            "category": "Тактика",
            "schemes": [
                {
                    "title": "Бронегрупа в атаці",
                    "description": "Взаємодія танків і механізованої піхоти",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cmd",  "x": 400, "y": 30,  "label": "КП бронегрупи",       "type": "command_post", "description": "Управляє діями бронегрупи з БМП командира", "color": None},
                            {"id": "t1",   "x": 150, "y": 180, "label": "Танковий взвод",      "type": "armor",        "description": "3 танки Т-64/Т-72. Прориває оборону і пригнічує ВВТ противника", "color": None},
                            {"id": "m1",   "x": 400, "y": 180, "label": "Мех. взвод",          "type": "mechanized",   "description": "3 БМП-2. Слідує за танками, зачищає місцевість та знищує піхоту", "color": None},
                            {"id": "m2",   "x": 650, "y": 180, "label": "Мех. взвод (рез.)",   "type": "mechanized",   "description": "Резерв. Розвиває успіх або прикриває фланг", "color": None},
                            {"id": "obj",  "x": 400, "y": 380, "label": "Об'єкт атаки",        "type": "area",         "description": "Рубіж який необхідно захопити", "color": None},
                            {"id": "obs",  "x": 650, "y": 380, "label": "Пункт спостереження", "type": "observation_post","description": "Координує вогонь артилерії та авіації", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cmd", "target": "t1",  "label": "управляє"},
                            {"id": "e2", "source": "cmd", "target": "m1",  "label": "управляє"},
                            {"id": "e3", "source": "cmd", "target": "m2",  "label": "управляє"},
                            {"id": "e4", "source": "t1",  "target": "obj", "label": "атакує"},
                            {"id": "e5", "source": "m1",  "target": "obj", "label": "слідує"},
                            {"id": "e6", "source": "obs", "target": "obj", "label": "коригує вогонь"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Бронегрупа", "definition": "Тактична група у складі танків і механізованої піхоти, призначена для прориву і розвитку успіху."},
                {"title": "БМП (Бойова машина піхоти)", "definition": "Бронегусенична машина для транспортування піхоти і підтримки її вогнем. БМП-2 озброєна 30мм гарматою."},
                {"title": "Танконебезпечний напрямок", "definition": "Ділянка місцевості, придатна для масованого застосування танків противника. Прикривається ПТЗ та мінними полями."},
                {"title": "Протитанковий ракетний комплекс (ПТРК)", "definition": "Зброя для ураження бронетехніки керованими ракетами. Стугна-П, Корнет, Javelin."},
                {"title": "Кумулятивний снаряд", "definition": "Бронебійний снаряд, що пробиває броню струменем металу при вибуху кумулятивного заряду."},
                {"title": "Активна броня (ERA)", "definition": "Динамічний захист танка. Вибухові пластини на корпусі, що підриваються при попаданні кумулятивного снаряда."},
                {"title": "Секторний вогонь", "definition": "Вогонь з бронетехніки по призначеному сектору. Координується командиром для недопущення зіткнень."},
            ],
        },
        {
            "title": "Артилерійська підготовка",
            "description": (
                "Організація та управління вогнем артилерії. "
                "Корегування вогню, топогеодезична прив'язка батарей, "
                "вогневий вплив на цілі. Взаємодія з артилерією в бою."
            ),
            "category": "Вогнева підготовка",
            "schemes": [
                {
                    "title": "Система управління вогнем",
                    "description": "Ланцюг цілевказання та корегування артвогню",
                    "nodes_data": {
                        "nodes": [
                            {"id": "obs",  "x": 300, "y": 50,  "label": "Спостережний пункт",   "type": "observation_post","description": "Виявляє ціль, визначає координати, передає цілевказання", "color": None},
                            {"id": "kpd",  "x": 100, "y": 200, "label": "КП дивізіону",         "type": "command_post",   "description": "Отримує цілевказання, розраховує дані для стрільби", "color": None},
                            {"id": "bat",  "x": 300, "y": 200, "label": "Батарея",              "type": "artillery",      "description": "Відкриває вогонь по команді. 6 гармат або САУ Гвоздика", "color": None},
                            {"id": "bat2", "x": 500, "y": 200, "label": "Резервна батарея",    "type": "artillery",      "description": "Готова до відкриття вогню по команді або за запасними даними", "color": None},
                            {"id": "tgt",  "x": 300, "y": 380, "label": "Ціль",               "type": "area",           "description": "Живa сила, ВВТ, укріплені позиції противника", "color": None},
                            {"id": "kor",  "x": 550, "y": 380, "label": "Коригування",        "type": "action",         "description": "Після розриву снаряда спостерігач передає відхилення для уточнення вогню", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "obs",  "target": "kpd",  "label": "цілевказання"},
                            {"id": "e2", "source": "kpd",  "target": "bat",  "label": "команда вогонь"},
                            {"id": "e3", "source": "kpd",  "target": "bat2", "label": "дані"},
                            {"id": "e4", "source": "bat",  "target": "tgt",  "label": "вогонь"},
                            {"id": "e5", "source": "obs",  "target": "kor",  "label": "спостерігає"},
                            {"id": "e6", "source": "kor",  "target": "kpd",  "label": "поправки"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Коригування вогню", "definition": "Внесення поправок у дані для стрільби на підставі спостережень за результатами вогню."},
                {"title": "Вилка", "definition": "Метод пристрілювання, при якому визначається відстань між перельотом і недольотом для знаходження прицілу."},
                {"title": "АРТА (Артилерійська розвідка та вогонь)", "definition": "Комплекс заходів з розвідки цілей і ведення вогню для їх ураження."},
                {"title": "САУ (Самохідна артилерійська установка)", "definition": "Артилерійська гармата на самохідному шасі. 2С1 Гвоздика — 122мм. 2С3 Акація — 152мм."},
                {"title": "Рубіж безпечного видалення", "definition": "Мінімальна відстань від своїх військ, на якій може вести вогонь артилерія без ризику ураження."},
                {"title": "Дистанційне підривання", "definition": "Підрив снаряда на заданій висоті над метою. Ефективний проти відкритої живої сили та легких укриттів."},
                {"title": "Координатна система MGRS", "definition": "Система координат НАТО. Дозволяє однозначно визначити будь-яку точку на поверхні Землі."},
                {"title": "Топогеодезична прив'язка", "definition": "Визначення точних координат і дирекційного кута вогневих позицій артилерії для забезпечення точної стрільби."},
            ],
        },
        {
            "title": "Тактична розвідка",
            "description": (
                "Методи збору розвідувальних даних у бойових умовах. "
                "Дії розвідувального дозору, пошук, засідка. "
                "Спостереження за противником та визначення його намірів."
            ),
            "category": "Розвідка",
            "schemes": [
                {
                    "title": "Розвідувальний дозор",
                    "description": "Бойовий порядок і дії розвідувального дозору",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cmd",  "x": 400, "y": 30,  "label": "КП — зв'язок з батальйоном","type": "command_post",    "description": "Підтримує зв'язок, отримує та уточнює завдання", "color": None},
                            {"id": "doz1", "x": 200, "y": 150, "label": "Дозорна пара",           "type": "reconnaissance",   "description": "Висувається на 200–400м попереду. Перевіряє місцевість", "color": None},
                            {"id": "main", "x": 400, "y": 150, "label": "Основна група",          "type": "reconnaissance",   "description": "5–8 бійців. Рухається за дозорними, готова до бою", "color": None},
                            {"id": "obs1", "x": 150, "y": 300, "label": "Спост. пункт №1",        "type": "observation_post", "description": "Стаціонарний пост для тривалого спостереження за об'єктом", "color": None},
                            {"id": "obs2", "x": 400, "y": 300, "label": "Спост. пункт №2",        "type": "observation_post", "description": "Маскований пункт для спостереження за дорогами", "color": None},
                            {"id": "area", "x": 650, "y": 200, "label": "Район розвідки",         "type": "area",             "description": "Територія призначена для розвідки та збору інформації", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cmd",  "target": "doz1", "label": "висилає"},
                            {"id": "e2", "source": "doz1", "target": "main", "label": "200-400м"},
                            {"id": "e3", "source": "main", "target": "obs1", "label": "виставляє"},
                            {"id": "e4", "source": "main", "target": "obs2", "label": "виставляє"},
                            {"id": "e5", "source": "main", "target": "area", "label": "діє в"},
                            {"id": "e6", "source": "obs1", "target": "cmd",  "label": "доповідає"},
                            {"id": "e7", "source": "obs2", "target": "cmd",  "label": "доповідає"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Розвідувальний дозор", "definition": "Підрозділ від відділення до взводу, що висилається для ведення розвідки в певному районі або напрямку."},
                {"title": "Пошук", "definition": "Спосіб ведення розвідки шляхом прихованого огляду місцевості та об'єктів для захоплення полоненого або документів."},
                {"title": "Засідка (розвідувальна)", "definition": "Заздалегідь підготовлений і прихований захід для захоплення полоненого або знищення малих груп противника."},
                {"title": "Легенда", "definition": "Зведення розвідувальних даних про противника: склад, розташування, вооружение та наміри."},
                {"title": "НСП (Нічний прилад спостереження)", "definition": "Оптико-електронний прилад для спостереження в умовах обмеженої видимості. ПНВ-57, ПНВ-10Т."},
                {"title": "Маскування", "definition": "Комплекс заходів для приховування особового складу і техніки від спостереження і розпізнавання противником."},
                {"title": "Нейтральна смуга", "definition": "Ділянка між передніми краями сторін, що контролюється розвідкою обох сторін."},
                {"title": "Захоплення полоненого", "definition": "Основне завдання тактичної розвідки. Полонений є цінним джерелом розвідувальних відомостей."},
            ],
        },
        {
            "title": "Психологічна підготовка та стресостійкість",
            "description": (
                "Психологічна стійкість військовослужбовця в бойових умовах. "
                "Управління стресом, бойова психологічна травма, ПТСР. "
                "Методи збереження боєздатності підрозділу."
            ),
            "category": "Психологічна підготовка",
            "schemes": [
                {
                    "title": "Реакція на стрес і способи подолання",
                    "description": "Психологічний алгоритм дій при бойовому стресі",
                    "nodes_data": {
                        "nodes": [
                            {"id": "str",  "x": 300, "y": 50,  "label": "Бойовий стрес",        "type": "action", "description": "Гостра реакція на бойову ситуацію: тремтіння, страх, параліч. Є нормальною реакцією", "color": None},
                            {"id": "br",   "x": 100, "y": 200, "label": "Тактичне дихання",     "type": "action", "description": "Вдих 4 сек — затримка 4 сек — видих 4 сек. Знижує ЧСС і відновлює контроль", "color": None},
                            {"id": "task", "x": 300, "y": 200, "label": "Фокус на задачі",       "type": "action", "description": "Переключення уваги на конкретне завдання замість оцінки загрози", "color": None},
                            {"id": "team", "x": 500, "y": 200, "label": "Взаємна підтримка",    "type": "unit",   "description": "Бойовий побратим — основний ресурс психологічної підтримки", "color": None},
                            {"id": "com",  "x": 300, "y": 380, "label": "Командир",             "type": "command_post","description": "Оцінює стан бійців, приймає рішення про ротацію або психологічну паузу", "color": None},
                            {"id": "med",  "x": 100, "y": 380, "label": "Психолог / медик",     "type": "medical","description": "При гострому стресі або ПТСР — направлення до психолога", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "str",  "target": "br",   "label": "застосувати"},
                            {"id": "e2", "source": "str",  "target": "task", "label": "переключитись"},
                            {"id": "e3", "source": "str",  "target": "team", "label": "звернутись"},
                            {"id": "e4", "source": "br",   "target": "task", "label": "потім"},
                            {"id": "e5", "source": "com",  "target": "med",  "label": "направляє"},
                            {"id": "e6", "source": "com",  "target": "str",  "label": "відслідковує"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "ПТСР (Посттравматичний стресовий розлад)", "definition": "Психічний розлад, що розвивається після впливу надзвичайно стресових подій. Симптоми: флешбеки, кошмари, уникання, гіперзбудливість."},
                {"title": "Бойова психологічна травма", "definition": "Гостра психологічна реакція на бойовий досвід. Може виявлятися одразу або через деякий час."},
                {"title": "Тактичне дихання", "definition": "Техніка контрольованого дихання (4-4-4) для зниження рівня стресу і відновлення когнітивного контролю в бою."},
                {"title": "Бойова втома", "definition": "Стан зниженої боєздатності внаслідок тривалого стресу, недосипу та фізичного виснаження."},
                {"title": "Ротація", "definition": "Заміна підрозділів на передовій лінії для відновлення та відпочинку. Запобігає накопиченню бойової втоми."},
                {"title": "Дебрифінг", "definition": "Групова процедура обговорення бойового досвіду після виходу з бою. Знижує ризик розвитку ПТСР."},
                {"title": "Бойова ланцюжок", "definition": "Взаємозалежність бійців у підрозділі. Сильний соціальний зв'язок між побратимами є ключовим фактором психологічної стійкості."},
            ],
        },
        {
            "title": "Управління підрозділами та зв'язок",
            "description": (
                "Організація командування та управління в бою. "
                "Структура командних пунктів, засоби зв'язку, "
                "порядок доповідей та постановки завдань."
            ),
            "category": "Управління",
            "schemes": [
                {
                    "title": "Система управління взводом",
                    "description": "Ієрархія командування взводу в бою",
                    "nodes_data": {
                        "nodes": [
                            {"id": "rota", "x": 400, "y": 30,  "label": "КП роти",              "type": "command_post",    "description": "Командир роти. Ставить завдання взводам та координує їх дії", "color": None},
                            {"id": "vzv",  "x": 400, "y": 160, "label": "КП взводу",            "type": "command_post",    "description": "Командир взводу з заступником. Управляє відділеннями", "color": None},
                            {"id": "v1",   "x": 150, "y": 300, "label": "1 відділення",         "type": "infantry",        "description": "8–9 бійців. Командир відділення — молодший сержант", "color": None},
                            {"id": "v2",   "x": 400, "y": 300, "label": "2 відділення",         "type": "infantry",        "description": "8–9 бійців. Виконує основне завдання взводу", "color": None},
                            {"id": "v3",   "x": 650, "y": 300, "label": "3 відділення",         "type": "infantry",        "description": "8–9 бійців. Забезпечує фланги та резерв", "color": None},
                            {"id": "log",  "x": 400, "y": 430, "label": "Тил взводу",           "type": "logistics",       "description": "Боєприпаси, харчування, евакуація поранених", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "rota","target": "vzv", "label": "завдання"},
                            {"id": "e2", "source": "vzv", "target": "v1",  "label": "наказ"},
                            {"id": "e3", "source": "vzv", "target": "v2",  "label": "наказ"},
                            {"id": "e4", "source": "vzv", "target": "v3",  "label": "наказ"},
                            {"id": "e5", "source": "vzv", "target": "log", "label": "забезпечення"},
                            {"id": "e6", "source": "v1",  "target": "vzv", "label": "доповідь"},
                            {"id": "e7", "source": "v2",  "target": "vzv", "label": "доповідь"},
                            {"id": "e8", "source": "v3",  "target": "vzv", "label": "доповідь"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Бойовий наказ", "definition": "Наказ командира підрозділу, що визначає місію, завдання, напрямки дій та порядок взаємодії."},
                {"title": "METT-TC", "definition": "Методика оцінки бойової обстановки: місія, противник, місцевість, час, кількість особового складу та засоби."},
                {"title": "FRAGO (Фрагментарний наказ)", "definition": "Скорочений оперативний наказ, що передається в ситуації браку часу. Доповнює попередні накази."},
                {"title": "P4 (Personnel, Position, Posture, Plan)", "definition": "Формат ситуаційного доповідання: особовий склад, позиція, стан підготовки, план дій."},
                {"title": "Кодова таблиця", "definition": "Засіб кодування відкритих переговорів по радіо для захисту від прослуховування противником."},
                {"title": "КП (Командний пункт)", "definition": "Місце де командир разом зі штабом здійснює управління підрозділом. Обладнується засобами зв'язку."},
                {"title": "Зв'язок по радіо", "definition": "Основний засіб управління в бою. Радіостанції Motorola, Harris, PRC-148. Правила роботи: коротко, чітко, позивний."},
            ],
        },
        {
            "title": "Міжнародне гуманітарне право",
            "description": (
                "Правила ведення збройного конфлікту за нормами МГП. "
                "Женевські конвенції, захист цивільних осіб і поранених. "
                "Заборонені методи і засоби ведення бойових дій."
            ),
            "category": "Правова підготовка",
            "schemes": [
                {
                    "title": "Категорії захисту МГП",
                    "description": "Особи і об'єкти під захистом МГП",
                    "nodes_data": {
                        "nodes": [
                            {"id": "mhp",  "x": 400, "y": 30,  "label": "МГП",                  "type": "area",   "description": "Міжнародне гуманітарне право — сукупність норм, що обмежують методи ведення бойових дій", "color": None},
                            {"id": "wnd",  "x": 150, "y": 200, "label": "Поранені і хворі",      "type": "medical","description": "Захищені Женевською конвенцією І. Не можуть бути предметом нападу", "color": None},
                            {"id": "civ",  "x": 400, "y": 200, "label": "Цивільні особи",        "type": "unit",   "description": "Захищені від прямого нападу. Принцип розрізнення — основа МГП", "color": None},
                            {"id": "pow",  "x": 650, "y": 200, "label": "Військовополонені",     "type": "unit",   "description": "ЖК III. Мають право на гуманне поводження і базові умови утримання", "color": None},
                            {"id": "obj",  "x": 250, "y": 380, "label": "Захищені об'єкти",      "type": "area",   "description": "Лікарні, культурні пам'ятки, ГЕС, АЕС. Особливий режим захисту", "color": None},
                            {"id": "ban",  "x": 550, "y": 380, "label": "Заборонені методи",     "type": "action", "description": "Терор, тортури, мародерство, застосування отруйної зброї — заборонені за будь-яких умов", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "mhp", "target": "wnd", "label": "захищає"},
                            {"id": "e2", "source": "mhp", "target": "civ", "label": "захищає"},
                            {"id": "e3", "source": "mhp", "target": "pow", "label": "захищає"},
                            {"id": "e4", "source": "mhp", "target": "obj", "label": "захищає"},
                            {"id": "e5", "source": "mhp", "target": "ban", "label": "забороняє"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Женевські конвенції", "definition": "Чотири міжнародні договори 1949 р., що встановлюють стандарти гуманного поводження в збройних конфліктах."},
                {"title": "Принцип розрізнення", "definition": "Основний принцип МГП: сторони конфлікту завжди зобов'язані розрізняти комбатантів і цивільних осіб."},
                {"title": "Комбатант", "definition": "Особа, що безпосередньо бере участь у збройному конфлікті. Має право застосовувати зброю і є законною воєнною ціллю."},
                {"title": "Військовополонений (ВП)", "definition": "Комбатант, захоплений у полон. Підлягає захисту за ЖК III. Зобов'язаний повідомити тільки ПІБ, дату народження, звання."},
                {"title": "Пропорційність", "definition": "Принцип МГП: збиток цивільному населенню не повинен бути надмірним порівняно з очікуваною воєнною перевагою."},
                {"title": "Захищені об'єкти", "definition": "Госпіталі, об'єкти культурної спадщини та ГО, що не підлягають нападу та мають позначатися відповідними знаками."},
                {"title": "Репресалії", "definition": "Заходи у відповідь на порушення права. Заборонені проти захищених осіб і об'єктів згідно з МГП."},
            ],
        },
        {
            "title": "Виживання в польових умовах",
            "description": (
                "Дії військовослужбовця в ізоляції від свого підрозділу. "
                "Пошук їжі і води, орієнтування без карти, будівництво укриттів. "
                "SERE — виживання, ухилення, опір, втеча."
            ),
            "category": "Виживання",
            "schemes": [
                {
                    "title": "Пріоритети виживання",
                    "description": "Ієрархія дій при ізоляції від підрозділу",
                    "nodes_data": {
                        "nodes": [
                            {"id": "st",   "x": 300, "y": 30,  "label": "STOP (зупинись і думай)", "type": "action",   "description": "Stop — Think — Observe — Plan. Не панікуй, оціни ситуацію", "color": None},
                            {"id": "sec",  "x": 100, "y": 180, "label": "Безпека",                 "type": "action",   "description": "Вийди з зони небезпеки, перевір поранення, сховайся від спостереження", "color": None},
                            {"id": "aid",  "x": 300, "y": 180, "label": "Медична допомога",        "type": "medical",  "description": "Надай першу допомогу собі. Зупини кровотечу, накрийся", "color": None},
                            {"id": "sig",  "x": 500, "y": 180, "label": "Сигналізація",            "type": "action",   "description": "Засоби виклику допомоги: дзеркало, ракетниця, вогонь, радіо EPIRB", "color": None},
                            {"id": "shel", "x": 150, "y": 340, "label": "Укриття",                 "type": "area",     "description": "Захист від погоди: намет, схованка, укриття з гілок. Пріоритет при холоді", "color": None},
                            {"id": "wat",  "x": 300, "y": 440, "label": "Вода",                   "type": "action",   "description": "Знайти, знезаразити (фільтр, кип'ятіння, таблетки). Без води — 3 дні", "color": None},
                            {"id": "food", "x": 450, "y": 340, "label": "Їжа",                    "type": "action",   "description": "Ягоди, коріння, комахи, ловля риби. Без їжі — до 3 тижнів", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "st",   "target": "sec",  "label": "спочатку"},
                            {"id": "e2", "source": "st",   "target": "aid",  "label": "якщо поранений"},
                            {"id": "e3", "source": "st",   "target": "sig",  "label": "якщо є зв'язок"},
                            {"id": "e4", "source": "sec",  "target": "shel", "label": "потім"},
                            {"id": "e5", "source": "shel", "target": "wat",  "label": "потім"},
                            {"id": "e6", "source": "wat",  "target": "food", "label": "потім"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "SERE", "definition": "Survival, Evasion, Resistance, Escape — програма підготовки до дій при ізоляції від свого підрозділу та потраплянні в полон."},
                {"title": "Ізоляція", "definition": "Ситуація, коли військовослужбовець або група відірвані від своїх сил і перебувають у ворожому середовищі."},
                {"title": "Евазія", "definition": "Уникнення захоплення противником при діях в ізоляції. Рух уночі, використання місцевості."},
                {"title": "Знезараження води", "definition": "Очищення води від патогенів: кип'ятіння (3 хв), фільтрація, таблетки пантоциду або йоду."},
                {"title": "Ліхтар Люмен", "definition": "Переносне джерело світла, що дозволяє діяти вночі без демаскування. Вибирається за яскравістю та часом роботи."},
                {"title": "Аварійне сухе пайко (НЗ)", "definition": "Недоторканний запас їжі на 3 дні. Включає висококалорійні продукти тривалого зберігання."},
                {"title": "Сигнальне дзеркало", "definition": "Аварійний сигнальний пристрій. Відбитий промінь видно на відстані до 10 км. Ефективний для зв'язку з авіацією."},
            ],
        },
        {
            "title": "Протидія БПЛА та засоби РЕБ",
            "description": (
                "Загрози з боку безпілотних літальних апаратів. "
                "Виявлення, класифікація та знищення БПЛА. "
                "Засоби радіоелектронної боротьби. Маскування від повітряного спостереження."
            ),
            "category": "Протидія БПЛА",
            "schemes": [
                {
                    "title": "Система протидії БПЛА",
                    "description": "Рівні і засоби боротьби з безпілотниками",
                    "nodes_data": {
                        "nodes": [
                            {"id": "bpla", "x": 400, "y": 30,  "label": "БПЛА противника",     "type": "area",           "description": "Розвідувальний або ударний БПЛА. Mavic, Autel, FPV-дрон, Shahed-136", "color": None},
                            {"id": "obs",  "x": 150, "y": 180, "label": "Пост виявлення",      "type": "observation_post","description": "Візуальне і акустичне спостереження. Радіолокаційний засіб Drone Detector", "color": None},
                            {"id": "reb",  "x": 400, "y": 180, "label": "Засіб РЕБ",           "type": "engineering",    "description": "Ставить завади на частотах управління БПЛА. Глушить GPS сигнал", "color": None},
                            {"id": "ad",   "x": 650, "y": 180, "label": "Вогнева протидія",    "type": "air_defense",    "description": "ПЗРК Игла/Stinger, ЗУ-23-2, малокаліберна зенітна артилерія", "color": None},
                            {"id": "mask", "x": 150, "y": 350, "label": "Маскування",          "type": "action",         "description": "Маскувальні сітки від теплового і оптичного виявлення. Маскхалат", "color": None},
                            {"id": "disp", "x": 400, "y": 350, "label": "Розосередження",      "type": "action",         "description": "Зменшення концентрації техніки і людей для зниження збитків від удару", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "bpla","target": "obs",  "label": "виявляє"},
                            {"id": "e2", "source": "obs", "target": "reb",  "label": "ціль"},
                            {"id": "e3", "source": "obs", "target": "ad",   "label": "ціль"},
                            {"id": "e4", "source": "reb", "target": "bpla", "label": "подавлення"},
                            {"id": "e5", "source": "ad",  "target": "bpla", "label": "знищення"},
                            {"id": "e6", "source": "mask","target": "obs",  "label": "ускладнює виявлення"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "FPV-дрон", "definition": "Безпілотник з відеопередачею від першої особи. Використовується як зброя — з кумулятивним або осколковим зарядом."},
                {"title": "Shahed-136", "definition": "Іранський барражуючий боєприпас, що застосовується рф. Має турбореактивний двигун і осколково-фугасну бойову частину."},
                {"title": "РЕБ (Радіоелектронна боротьба)", "definition": "Дії з придушення, виявлення та захисту від радіоелектронних засобів противника."},
                {"title": "ПЗРК (Переносний зенітний ракетний комплекс)", "definition": "Igла, Стрела, Stinger — переносна зброя для знищення низьколетячих цілей."},
                {"title": "Drone Detector", "definition": "Засіб виявлення БПЛА за радіовипромінюванням. Визначає частоту та напрямок управляючого сигналу."},
                {"title": "Баражуючий боєприпас", "definition": "Безпілотний літальний апарат-камікадзе, що тривалий час барражує над районом, а потім атакує ціль."},
                {"title": "Теплова пастка", "definition": "Засіб захисту авіації та бронетехніки від керованих ракет з тепловою ГСН. Відволікає ракету від цілі."},
            ],
        },
        {
            "title": "Логістика та тилове забезпечення",
            "description": (
                "Організація забезпечення підрозділів у бою. "
                "Підвіз боєприпасів, ПММ, продовольства. "
                "Технічне обслуговування техніки та евакуація."
            ),
            "category": "Логістика",
            "schemes": [
                {
                    "title": "Тилове забезпечення батальйону",
                    "description": "Потоки забезпечення від бригади до підрозділів",
                    "nodes_data": {
                        "nodes": [
                            {"id": "brig", "x": 400, "y": 30,  "label": "Тил бригади",          "type": "logistics",  "description": "Склади боєприпасів, ПММ, продовольства бригадного рівня", "color": None},
                            {"id": "btn",  "x": 400, "y": 160, "label": "Тил батальйону",       "type": "logistics",  "description": "Пункт технічного обслуговування та підвезення", "color": None},
                            {"id": "med",  "x": 150, "y": 300, "label": "МПБ (медпункт)",       "type": "medical",    "description": "Медичний пункт батальйону. Надає кваліфіковану допомогу", "color": None},
                            {"id": "tech", "x": 400, "y": 300, "label": "Рем. відновлення",     "type": "engineering","description": "Технічна допомога та ремонт озброєння і техніки в польових умовах", "color": None},
                            {"id": "rota", "x": 650, "y": 300, "label": "Тил роти",             "type": "logistics",  "description": "Забезпечення боєприпасами, їжею та водою на рівні роти", "color": None},
                            {"id": "evac", "x": 150, "y": 430, "label": "Евакуація техніки",    "type": "action",     "description": "Евакуатор БРЕМ витягує пошкоджену техніку з-під вогню", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "brig","target": "btn",  "label": "підвезення"},
                            {"id": "e2", "source": "btn", "target": "med",  "label": "евакуація"},
                            {"id": "e3", "source": "btn", "target": "tech", "label": "ремонт"},
                            {"id": "e4", "source": "btn", "target": "rota", "label": "забезпечення"},
                            {"id": "e5", "source": "tech","target": "evac", "label": "евакуює"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "ПММ (Паливно-мастильні матеріали)", "definition": "Паливо, масла і мастила для техніки. Облік ведеться в літрах і нормується на підставі пробігу та роботи двигунів."},
                {"title": "БРЕМ (Бронована ремонтно-евакуаційна машина)", "definition": "Спеціальна машина для буксирування та евакуації пошкодженої бронетехніки з-під вогню."},
                {"title": "Добовий раціон харчування", "definition": "Встановлений набір продуктів для харчування одного військовослужбовця на добу. ІРП — індивідуальний раціон харчування."},
                {"title": "Денний запас боєприпасів", "definition": "Кількість боєприпасів, що виділяється підрозділу для ведення бойових дій протягом доби."},
                {"title": "Рухомий пункт живлення", "definition": "Пересувна кухня або термосна доставка їжі для підрозділів на передовій."},
                {"title": "Підвіз", "definition": "Доставка матеріальних засобів підрозділам. Здійснюється вночі, по укритих маршрутах, малими транспортними засобами."},
                {"title": "Норма витрати", "definition": "Встановлена кількість матеріальних засобів на одиницю часу або бойову операцію."},
            ],
        },
        {
            "title": "Взаємодія з авіацією (CAS)",
            "description": (
                "Організація підтримки наземних військ авіацією. "
                "Цілевказання, управління авіаударом, захист своїх підрозділів. "
                "Процедури JTAC та Forward Air Controller."
            ),
            "category": "Тактика",
            "schemes": [
                {
                    "title": "Запит авіаційної підтримки",
                    "description": "Алгоритм запиту та виконання авіаційного удару",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cmd",  "x": 400, "y": 30,  "label": "Командир підрозділу",  "type": "command_post",    "description": "Виявляє ціль і приймає рішення на запит авіаційної підтримки", "color": None},
                            {"id": "jtac", "x": 150, "y": 180, "label": "JTAC / FAC",           "type": "observation_post","description": "Спеціаліст з наведення авіації. Координує удар і захищає своїх", "color": None},
                            {"id": "op",   "x": 400, "y": 180, "label": "Центр управління",     "type": "command_post",    "description": "Отримує запит і відправляє авіацію. Координує завдання", "color": None},
                            {"id": "ac",   "x": 650, "y": 180, "label": "Авіаційна група",      "type": "air_defense",     "description": "Пара/четвірка штурмовиків або гелікоптерів", "color": None},
                            {"id": "tgt",  "x": 400, "y": 380, "label": "Ціль",                "type": "area",            "description": "Засоби і позиції противника — ціль для авіаційного удару", "color": None},
                            {"id": "fri",  "x": 150, "y": 380, "label": "Свої підрозділи",     "type": "infantry",        "description": "ВАЖЛИВО: позначити маркерами VS-17 або лазером. Захист від дружнього вогню", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cmd",  "target": "jtac","label": "наказ"},
                            {"id": "e2", "source": "jtac", "target": "op",  "label": "запит 9-рядковий"},
                            {"id": "e3", "source": "op",   "target": "ac",  "label": "завдання"},
                            {"id": "e4", "source": "ac",   "target": "tgt", "label": "удар"},
                            {"id": "e5", "source": "jtac", "target": "ac",  "label": "наведення"},
                            {"id": "e6", "source": "jtac", "target": "fri", "label": "позначає"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "CAS (Close Air Support)", "definition": "Авіаційна підтримка наземних військ. Удар по наземних цілях близько до своїх підрозділів."},
                {"title": "JTAC (Joint Terminal Attack Controller)", "definition": "Спеціаліст, що управляє авіаційним ударом з землі. Безпосередньо бачить ціль і підтверджує удар."},
                {"title": "9-рядковий запит (9-Line MEDEVAC/CAS)", "definition": "Стандартизований формат запиту медичної або авіаційної підтримки. Складається з 9 обов'язкових позицій."},
                {"title": "VS-17", "definition": "Сигнальна панель для позначення своїх підрозділів авіації. Помаранчевий і рожевий кольори. Видна з висоти до 1500м."},
                {"title": "Дружній вогонь (Fratricide)", "definition": "Ненавмисне ураження своїх підрозділів. Запобігається чіткою ідентифікацією цілей і позначенням своїх."},
                {"title": "Вікно удару", "definition": "Часовий проміжок, протягом якого авіація може атакувати ціль. Визначається заздалегідь і не може бути перевищений."},
                {"title": "Лазерний цілевказівник", "definition": "Пристрій для підсвічування цілі лазерним променем. Авіаційна ракета з лазерною ГСН наводиться на освітлену ціль."},
            ],
        },
        {
            "title": "Фізична підготовка та функціональний фітнес",
            "description": (
                "Система фізичної підготовки військовослужбовця. "
                "Нормативи здачі ФП, функціональні вправи для польових умов, "
                "відновлення і харчування в ході бойових дій."
            ),
            "category": "Фізична підготовка",
            "schemes": [
                {
                    "title": "Структура тренувального плану",
                    "description": "Тижневий план фізичної підготовки взводу",
                    "nodes_data": {
                        "nodes": [
                            {"id": "mon",  "x": 100, "y": 200, "label": "Пн: Сила",             "type": "action",  "description": "Тяга, присіди, жим. Силові вправи з навантаженням. Основний тренувальний день", "color": None},
                            {"id": "tue",  "x": 300, "y": 100, "label": "Вт: Витривалість",     "type": "action",  "description": "Крос 5-10 км. Марш-кидок в спорядженні. Розвиток серцево-судинної системи", "color": None},
                            {"id": "wed",  "x": 500, "y": 200, "label": "Ср: Функціонал",       "type": "action",  "description": "Смуга перешкод, перенесення пораненого, стрибки. Бойові навантаження", "color": None},
                            {"id": "thu",  "x": 300, "y": 300, "label": "Чт: Відновлення",      "type": "action",  "description": "Стретчинг, плавання або легкий крос. Відновлення м'язів", "color": None},
                            {"id": "fri",  "x": 100, "y": 400, "label": "Пт: HIIT",             "type": "action",  "description": "Інтервальне тренування. Берпі, спринти, підтягування на результат", "color": None},
                            {"id": "norm", "x": 600, "y": 380, "label": "Нормативи ФП",         "type": "area",    "description": "Крос 3 км, підтягування, згинання-розгинання, перенесення вантажу 40 кг", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "mon","target": "tue",  "label": None},
                            {"id": "e2", "source": "tue","target": "wed",  "label": None},
                            {"id": "e3", "source": "wed","target": "thu",  "label": None},
                            {"id": "e4", "source": "thu","target": "fri",  "label": None},
                            {"id": "e5", "source": "fri","target": "norm", "label": "підготовка до"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Функціональна фізична підготовка (ФФП)", "definition": "Система тренувань, що розвиває якості необхідні для виконання бойових завдань: силу, витривалість, спритність."},
                {"title": "HIIT (High-Intensity Interval Training)", "definition": "Високоінтенсивне інтервальне тренування. Чергування максимального навантаження і відпочинку."},
                {"title": "Марш-кидок", "definition": "Прискорений рух підрозділу у повному спорядженні. Нормативна дистанція: 3 км за 15 хв (зі зброєю і бронежилетом)."},
                {"title": "Смуга перешкод", "definition": "Спеціально обладнаний маршрут з різними перешкодами для розвитку фізичних якостей і тактичних навичок."},
                {"title": "ФА (Фізична активність)", "definition": "Мінімальний рівень фізичної підготовленості військовослужбовця, що визначається системою нормативів."},
                {"title": "Відновлення", "definition": "Комплекс заходів після фізичних навантажень: стретчинг, харчування, сон. Запобігає перетренованості."},
                {"title": "Тактична стретч-естафета", "definition": "Спільне розтягування підрозділу перед та після тренування для профілактики травм."},
            ],
        },
        {
            "title": "Стройова підготовка",
            "description": (
                "Стройові прийоми та рухи підрозділу. "
                "Шикування, перешикування, рух стройовим кроком. "
                "Виконання вітань та урочистих маршів."
            ),
            "category": "Стройова підготовка",
            "schemes": [
                {
                    "title": "Шикування роти в шеренгу",
                    "description": "Схема розташування підрозділів при шикуванні",
                    "nodes_data": {
                        "nodes": [
                            {"id": "cmd",  "x": 400, "y": 30,  "label": "Командир роти",        "type": "command_post","description": "Стоїть перед серединою фронту роти на 10 кроків", "color": None},
                            {"id": "p1",   "x": 100, "y": 180, "label": "1 взвод (правий)",     "type": "infantry",   "description": "Стає на правий фланг. Перший номер — найвищий боєць", "color": None},
                            {"id": "p2",   "x": 400, "y": 180, "label": "2 взвод (центр)",      "type": "infantry",   "description": "Центральний взвод. Рівняння відбувається по правому флангу", "color": None},
                            {"id": "p3",   "x": 700, "y": 180, "label": "3 взвод (лівий)",      "type": "infantry",   "description": "Стає на лівий фланг", "color": None},
                            {"id": "flag", "x": 400, "y": 320, "label": "Бойовий прапор",       "type": "area",       "description": "Символ частини. Несеться прапорщиком при урочистих шикуваннях", "color": None},
                        ],
                        "edges": [
                            {"id": "e1", "source": "cmd","target": "p1",  "label": "команда"},
                            {"id": "e2", "source": "cmd","target": "p2",  "label": "команда"},
                            {"id": "e3", "source": "cmd","target": "p3",  "label": "команда"},
                            {"id": "e4", "source": "p1", "target": "flag","label": "правий від"},
                        ],
                    },
                },
            ],
            "terms": [
                {"title": "Шеренга", "definition": "Стрій, у якому бійці розташовані в один ряд обличчям в один бік. Основний вид стройового шикування."},
                {"title": "Колона", "definition": "Стрій, у якому бійці розташовані в потилицю одне одному. Застосовується при русі маршем."},
                {"title": "Рівняння", "definition": "Вирівнювання строю по фланговому або середньому. Виконується за командою Рівняйсь!"},
                {"title": "Стройовий крок", "definition": "Чіткий крок з повним підніманням стопи та енергійним рухом руки. Темп 110–120 кроків за хвилину."},
                {"title": "Вольний крок", "definition": "Похідний крок без дотримання чіткого рівняння та синхронності руху рук. Застосовується при маршах."},
                {"title": "Фланг", "definition": "Правий або лівий кінець шеренги чи колони. Відлік в шерензі — завжди з правого флангу."},
                {"title": "Інтервал", "definition": "Відстань між бійцями в шерензі — 1 крок (70–80 см). У похідному строю — залежно від умов."},
            ],
        },
    ]

    created = 0
    for td in extra_data:
        topic = Topic(
            title=td["title"],
            description=td["description"],
            category=td["category"],
            created_by_id=admin.id,
        )
        session.add(topic)
        await session.flush()

        for sd in td.get("schemes", []):
            scheme = Scheme(
                topic_id=topic.id,
                title=sd["title"],
                description=sd["description"],
                nodes_data=sd["nodes_data"],
            )
            session.add(scheme)

        for td_term in td.get("terms", []):
            term = Term(
                title=td_term["title"],
                definition=td_term["definition"],
                topic_id=topic.id,
            )
            session.add(term)

        created += 1
        print(f"[seed] Extra topic: {topic.title}")

    print(f"[seed] {created} extra topics seeded")


async def seed_pending_topic(session: AsyncSession, teacher: User):
    result = await session.execute(
        select(func.count()).select_from(Topic).where(Topic.status == TopicStatus.pending)
    )
    if result.scalar() > 0:
        print("[seed] Pending topic already exists, skipping")
        return
    topic = Topic(
        title="Радіозв'язок у підрозділі (на затвердженні)",
        description=(
            "Основи організації радіозв'язку на рівні відділення та взводу. "
            "Правила роботи на радіостанції, прихований зв'язок, дії при радіоперехопленні."
        ),
        category="Зв'язок",
        created_by_id=teacher.id,
        status=TopicStatus.pending,
    )
    session.add(topic)
    await session.flush()
    print(f"[seed] Pending topic created: {topic.title}")


async def seed_presentations(session: AsyncSession):
    """Create placeholder PDF files and Presentation records for all approved topics."""
    result = await session.execute(select(func.count()).select_from(Presentation))
    if result.scalar() > 0:
        print("[seed] Presentations already seeded, skipping")
        return

    result = await session.execute(
        select(Topic).where(Topic.status == TopicStatus.approved)
    )
    topics = result.scalars().all()

    uploads_dir = os.environ.get("UPLOADS_DIR", "uploads")
    total = 0

    for topic in topics:
        topic_dir = os.path.join(uploads_dir, f"topic_{topic.id}", "presentations")
        os.makedirs(topic_dir, exist_ok=True)

        for kind, suffix in [("lecture", "Лекція"), ("manual", "Практичний посібник")]:
            fname = f"{kind}_{topic.id}.pdf"
            fpath = os.path.join(topic_dir, fname)

            with open(fpath, "wb") as f:
                f.write(MINIMAL_PDF)

            file_url = f"/uploads/topic_{topic.id}/presentations/{fname}"
            pres = Presentation(
                topic_id=topic.id,
                title=f"{suffix} — {topic.title}",
                file_url=file_url,
                file_name=fname,
                file_type="application/pdf",
            )
            session.add(pres)
            total += 1

    print(f"[seed] {total} presentations seeded for {len(topics)} topics")


async def main():
    engine = create_async_engine(os.environ["DATABASE_URL"])
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        admin = await seed_admin(session)
        teacher = await seed_teacher(session)
        await seed_cadet(session)
        await seed_topics(session, admin)
        await seed_extra_topics(session, admin)
        await seed_pending_topic(session, teacher)
        await session.commit()
        # presentations need committed topic IDs
        await seed_presentations(session)
        await session.commit()

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
