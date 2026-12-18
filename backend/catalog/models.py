from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)
    slug = models.SlugField("Слаг", unique=True)

    class Meta:
        verbose_name = "категория"
        verbose_name_plural = "категории"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Material(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        verbose_name = "материал"
        verbose_name_plural = "материалы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Master(models.Model):
    """Профиль мастера: связан с пользователем из группы «Мастера»."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="master_profile",
        verbose_name="Пользователь",
    )
    name = models.CharField("Название мастерской", max_length=150)
    description = models.TextField("О мастере", blank=True)

    class Meta:
        verbose_name = "мастер"
        verbose_name_plural = "мастера"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    master = models.ForeignKey(
        Master, on_delete=models.PROTECT, related_name="products", verbose_name="Мастер"
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products", verbose_name="Категория"
    )
    material = models.ForeignKey(
        Material, on_delete=models.PROTECT, related_name="products", verbose_name="Материал"
    )
    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена, ₽", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("Остаток, шт.", default=0)
    image = models.ImageField("Фото", upload_to="products/", blank=True)
    is_active = models.BooleanField("Продаётся", default=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    search_text = models.CharField(max_length=1000, editable=False, blank=True)

    class Meta:
        verbose_name = "изделие"
        verbose_name_plural = "изделия"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0), name="product_price_positive"
            ),
        ]

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.pk])
    
    def save(self, *args, **kwargs):
        self.search_text = f"{self.name} {self.description}".lower()
        super().save(*args, **kwargs)