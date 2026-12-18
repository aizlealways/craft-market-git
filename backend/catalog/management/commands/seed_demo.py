from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from PIL import Image, ImageDraw

from accounts.roles import ensure_groups
from catalog.models import Category, Master, Material, Product

User = get_user_model()

CATEGORIES = [
    ("Посуда", "posuda"),
    ("Украшения", "ukrasheniya"),
    ("Декор", "dekor"),
    ("Игрушки", "igrushki"),
    ("Текстиль", "tekstil"),
]

MATERIALS = ["Керамика", "Дерево", "Кожа", "Стекло", "Лён"]

# логин, название мастерской, описание
MASTERS = [
    ("master1", "Гончарная мастерская Ивановых", "Керамика ручной работы с 2015 года."),
    ("master2", "Столярная мастерская Петра", "Изделия из дуба и ясеня."),
    ("master3", "Кожевенная студия Елены", "Кожаные аксессуары и украшения."),
    ("master4", "Стеклодув Орлов", "Авторское стекло и подвески."),
]
MASTER_PASSWORD = "master12345"

# (индекс мастера, слаг категории, материал, название, цена, остаток)
PRODUCTS = [
    (0, "posuda", "Керамика", "Кружка «Утро»", 1200, 15),
    (0, "posuda", "Керамика", "Глубокая тарелка", 1500, 10),
    (0, "posuda", "Керамика", "Набор из 4 пиал", 3200, 5),
    (0, "dekor", "Керамика", "Ваза для сухоцветов", 2400, 7),
    (0, "dekor", "Керамика", "Подсвечник «Луна»", 1800, 0),
    (0, "igrushki", "Керамика", "Свистулька-птичка", 450, 30),
    (1, "posuda", "Дерево", "Разделочная доска из дуба", 2800, 8),
    (1, "posuda", "Дерево", "Ложка для каши", 600, 25),
    (1, "dekor", "Дерево", "Настенная полка", 3900, 4),
    (1, "igrushki", "Дерево", "Деревянный конструктор", 2100, 12),
    (1, "igrushki", "Дерево", "Лошадка-качалка", 7500, 2),
    (1, "dekor", "Дерево", "Шкатулка с резьбой", 3300, 6),
    (2, "ukrasheniya", "Кожа", "Браслет плетёный", 1100, 20),
    (2, "ukrasheniya", "Кожа", "Серьги из кожи", 900, 18),
    (2, "dekor", "Кожа", "Закладка для книги", 350, 40),
    (2, "ukrasheniya", "Кожа", "Чокер «Ночь»", 1300, 0),
    (2, "tekstil", "Кожа", "Кошелёк ручной работы", 3600, 9),
    (3, "ukrasheniya", "Стекло", "Кулон «Капля»", 1700, 14),
    (3, "dekor", "Стекло", "Стеклянный шар «Лес»", 2600, 6),
    (3, "posuda", "Стекло", "Бокал ручной выдувки", 1900, 11),
    (3, "dekor", "Стекло", "Витраж на окно", 4800, 3),
    (3, "ukrasheniya", "Стекло", "Серьги-капельки", 1400, 16),
    (1, "tekstil", "Лён", "Льняная салфетка с вышивкой", 700, 22),
    (2, "tekstil", "Лён", "Льняная сумка-шоппер", 1600, 13),
]

COLORS = ["#b5651d", "#6b8e23", "#4682b4", "#a0522d", "#708090", "#8b5a96", "#c97b63"]


def make_photo(index):
    """Рисует простую картинку-заглушку: цветной фон и круг."""
    color = COLORS[index % len(COLORS)]
    image = Image.new("RGB", (600, 450), color)
    draw = ImageDraw.Draw(image)
    draw.ellipse((200, 125, 400, 325), fill="#f5efe6")
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = "Создаёт демо-данные: каталог, мастеров и демонстрационных пользователей"

    @transaction.atomic
    def handle(self, *args, **options):
        masters_group, managers_group = ensure_groups()

        self.create_user("buyer", "buyer12345", "Покупатель", "Демо")
        manager = self.create_user(
            "manager", "manager12345", "Менеджер", "Демо", is_staff=True
        )
        manager.groups.add(managers_group)
        self.create_user(
            "admin", "admin12345", "Администратор", "Демо",
            is_staff=True, is_superuser=True,
        )

        categories = {}
        for name, slug in CATEGORIES:
            categories[slug], _ = Category.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
        materials = {
            name: Material.objects.get_or_create(name=name)[0] for name in MATERIALS
        }

        masters = []
        for username, shop_name, description in MASTERS:
            user = self.create_user(username, MASTER_PASSWORD, shop_name, "")
            user.groups.add(masters_group)
            master, _ = Master.objects.get_or_create(
                user=user, defaults={"name": shop_name, "description": description}
            )
            masters.append(master)

        for index, (m_idx, slug, material, name, price, stock) in enumerate(PRODUCTS):
            product, created = Product.objects.get_or_create(
                master=masters[m_idx],
                name=name,
                defaults={
                    "category": categories[slug],
                    "material": materials[material],
                    "price": price,
                    "stock": stock,
                    "description": f"{name}. Ручная работа, материал: {material.lower()}.",
                },
            )
            if not product.image:
                product.image.save(f"product-{index + 1}.jpg", make_photo(index), save=True)

        self.stdout.write(self.style.SUCCESS(
            f"Готово: изделий — {Product.objects.count()}, мастеров — {Master.objects.count()}"
        ))

    def create_user(self, username, password, first_name, last_name, **extra):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"first_name": first_name, "last_name": last_name, **extra},
        )
        if created:
            user.set_password(password)
            user.save()
        return user