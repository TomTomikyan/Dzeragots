# -*- coding: utf-8 -*-
"""
МОДЕЛИ ДЛЯ МАГАЗИНА "ДЗЕРАГОРЦ" (Ручная работа)

Этот файл содержит определения моделей Django для нашего интернет-магазина.
Модели - это Python-классы, которые определяют структуру данных в базе данных.
Каждая модель становится таблицей в базе данных SQLite.
"""

from django.db import models
from django.utils import timezone


class Product(models.Model):
    """
    Модель Product (Товар) - представляет один товар ручной работы в магазине.

    Каждое поле модели становится колонкой в таблице базы данных:
    - CharField - текстовое поле с ограниченной длиной
    - TextField - текстовое поле без ограничения длины (для длинных текстов)
    - DecimalField - числовое поле для денежных значений (с точностью)
    - ImageField - поле для загрузки изображений
    - DateTimeField - поле для хранения даты и времени
    - BooleanField - логическое поле (True/False)
    """

    # Название товара на армянском языке
    # max_length=200 означает максимум 200 символов
    name = models.CharField(
        max_length=200,
        verbose_name="Անուն"  # Название поля в админ-панели
    )

    # Описание товара - длинный текст с подробной информацией
    # blank=True означает, что поле может быть пустым при создании
    description = models.TextField(
        blank=True,
        verbose_name="Նկարագրություն"
    )

    # Цена товара
    # max_digits=10 - максимум 10 цифр всего
    # decimal_places=2 - 2 цифры после запятой (например: 15000.50)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Գին"
    )

    # Изображение товара
    # upload_to='products/' - все изображения будут сохраняться в папку media/products/
    # blank=True, null=True - изображение не обязательно
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        verbose_name="Նկար"
    )

    # Количество товара на складе
    # default=0 - по умолчанию количество равно 0
    stock = models.IntegerField(
        default=0,
        verbose_name="Քանակ պահեստում"
    )

    # Дата и время создания записи товара
    # auto_now_add=True означает, что дата автоматически устанавливается при создании
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Ստեղծման ամսաթիվ"
    )

    # Флаг активности товара (показывать на сайте или нет)
    # default=True - по умолчанию товар активен и виден на сайте
    is_active = models.BooleanField(
        default=True,
        verbose_name="Ակտիվ"
    )

    class Meta:
        """
        Класс Meta содержит метаданные модели:
        - verbose_name: название модели в единственном числе (для админки)
        - verbose_name_plural: название модели во множественном числе
        - ordering: сортировка записей (по дате создания, новые первыми)
        """
        verbose_name = "Ապրանք"
        verbose_name_plural = "Ապրանքներ"
        ordering = ['-created_at']  # Минус означает обратную сортировку (новые сначала)

    def __str__(self):
        """
        Метод __str__ определяет, как объект будет отображаться в виде строки.
        Это используется в админ-панели и при отладке.
        Возвращаем название товара.
        """
        return self.name


class Order(models.Model):
    """
    Модель Order (Заказ) - представляет заказ покупателя.

    Заказ содержит информацию о товарах, которые клиент хочет купить,
    общую стоимость и статус обработки заказа.
    """

    # Статусы заказа - используем choices для ограничения возможных значений
    STATUS_CHOICES = [
        ('pending', 'Սպասվում է'),      # В ожидании
        ('processing', 'Մշակվում է'),   # В обработке
        ('completed', 'Ավարտված'),     # Завершен
        ('cancelled', 'Չեղարկված'),    # Отменен
    ]

    # Уникальный номер заказа
    # unique=True означает, что каждый заказ должен иметь уникальный номер
    # blank=True, null=True - номер может быть сгенерирован автоматически
    order_number = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
        verbose_name="Պատվերի համար"
    )

    # Общая стоимость заказа
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name="Ընդհանուր գին"
    )

    # Статус заказа
    # choices=STATUS_CHOICES ограничивает выбор только указанными вариантами
    # default='pending' - по умолчанию новый заказ в статусе "ожидание"
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Կարգավիճակ"
    )

    # Дата и время создания заказа
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Պատվերի ամսաթիվ"
    )

    # Дополнительные поля для информации о клиенте
    customer_name = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Անուն"
    )

    customer_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Հեռախոս"
    )

    customer_address = models.TextField(
        blank=True,
        verbose_name="Հասցե"
    )

    notes = models.TextField(
        blank=True,
        verbose_name="Նշումներ"
    )

    class Meta:
        verbose_name = "Պատվեր"
        verbose_name_plural = "Պատվերներ"
        ordering = ['-created_at']  # Новые заказы сначала

    def __str__(self):
        """
        Отображаем заказ в формате: "Заказ №[номер] - [дата]"
        """
        if self.order_number:
            return f"Պատվեր #{self.order_number}"
        return f"Պատվեր #{self.id}"

    def save(self, *args, **kwargs):
        """
        Переопределяем метод save() для автоматической генерации номера заказа.

        Метод save() вызывается каждый раз при сохранении объекта в базу данных.
        Если номер заказа не установлен, мы генерируем его автоматически.
        """
        if not self.order_number:
            # Генерируем уникальный номер заказа на основе текущей даты и времени
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            self.order_number = f"DZ{timestamp}"

        # Вызываем родительский метод save() для сохранения в базу данных
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """
    Модель OrderItem (Элемент заказа) - связывает заказ с конкретными товарами.

    Это промежуточная модель для связи многие-ко-многим между Order и Product.
    Один заказ может содержать много товаров, и один товар может быть в разных заказах.
    """

    # Связь с заказом (ForeignKey = внешний ключ)
    # on_delete=models.CASCADE означает: если заказ удален, удалить все его элементы
    # related_name='items' позволяет обращаться к элементам заказа через order.items.all()
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Պատվեր"
    )

    # Связь с товаром
    # on_delete=models.PROTECT означает: нельзя удалить товар, если он есть в заказах
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        verbose_name="Ապրանք"
    )

    # Количество единиц товара в заказе
    quantity = models.IntegerField(
        default=1,
        verbose_name="Քանակ"
    )

    # Цена товара на момент заказа
    # Сохраняем цену отдельно, т.к. цена товара в каталоге может измениться
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Գին"
    )

    class Meta:
        verbose_name = "Պատվերի տարր"
        verbose_name_plural = "Պատվերի տաррեր"

    def __str__(self):
        """
        Отображаем элемент в формате: "[Товар] x [количество]"
        """
        return f"{self.product.name} x {self.quantity}"

    def get_total_price(self):
        """
        Метод для вычисления общей стоимости этого элемента заказа.
        Общая стоимость = цена * количество
        """
        return self.price * self.quantity
