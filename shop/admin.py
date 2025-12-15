# -*- coding: utf-8 -*-
"""
АДМИНИСТРАТИВНАЯ ПАНЕЛЬ ДЛЯ МАГАЗИНА "ДЗЕРАГОРЦ"

Этот файл настраивает админ-панель Django для управления товарами и заказами.
Админ-панель Django - это встроенный интерфейс для управления данными в базе.

Для доступа к админ-панели нужно:
1. Создать суперпользователя: python manage.py createsuperuser
2. Запустить сервер: python manage.py runserver
3. Открыть в браузере: http://127.0.0.1:8000/admin/
"""

from django.contrib import admin
from .models import Product, Order, OrderItem


# Встроенный (inline) класс для отображения элементов заказа внутри заказа
class OrderItemInline(admin.TabularInline):
    """
    TabularInline позволяет редактировать связанные объекты (элементы заказа)
    прямо на странице родительского объекта (заказа).
    Это удобно, чтобы видеть все товары в заказе на одной странице.
    """
    model = OrderItem  # Модель, которую мы будем показывать встроенной
    extra = 1  # Количество пустых форм для добавления новых элементов
    fields = ['product', 'quantity', 'price']  # Поля, которые будут отображаться
    readonly_fields = []  # Поля только для чтения (пока пусто)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Класс ProductAdmin настраивает отображение модели Product в админ-панели.

    Декоратор @admin.register(Product) регистрирует эту модель в админке.
    Это альтернатива команде: admin.site.register(Product, ProductAdmin)
    """

    # list_display - поля, которые отображаются в списке товаров
    list_display = ['name', 'price', 'stock', 'is_active', 'created_at']

    # list_filter - фильтры в боковой панели для быстрой фильтрации
    list_filter = ['is_active', 'created_at']

    # search_fields - поля, по которым можно искать (появится строка поиска)
    search_fields = ['name', 'description']

    # list_editable - поля, которые можно редактировать прямо в списке
    list_editable = ['price', 'stock', 'is_active']

    # ordering - сортировка по умолчанию (новые товары сначала)
    ordering = ['-created_at']

    # fields - порядок полей на странице редактирования товара
    fields = ['name', 'description', 'price', 'image', 'stock', 'is_active']

    # list_per_page - количество товаров на одной странице
    list_per_page = 20


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Класс OrderAdmin настраивает отображение модели Order в админ-панели.
    """

    # Встраиваем элементы заказа (OrderItem) прямо в форму заказа
    inlines = [OrderItemInline]

    # Отображаем основную информацию о заказе в списке
    list_display = [
        'order_number',
        'customer_name',
        'customer_phone',
        'total_price',
        'status',
        'created_at'
    ]

    # Фильтры по статусу и дате создания
    list_filter = ['status', 'created_at']

    # Поиск по номеру заказа, имени и телефону клиента
    search_fields = ['order_number', 'customer_name', 'customer_phone']

    # Можно изменить статус прямо в списке заказов
    list_editable = ['status']

    # Сортировка: новые заказы сначала
    ordering = ['-created_at']

    # Поля только для чтения (автоматически генерируемые)
    readonly_fields = ['order_number', 'created_at']

    # Группировка полей на странице редактирования заказа
    fieldsets = (
        ('Основная информация', {
            'fields': ('order_number', 'status', 'total_price', 'created_at')
        }),
        ('Информация о клиенте', {
            'fields': ('customer_name', 'customer_phone', 'customer_address', 'notes')
        }),
    )

    # Количество заказов на странице
    list_per_page = 25


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """
    Класс OrderItemAdmin для управления элементами заказов.
    Обычно элементы заказа редактируются через встроенную форму в Order,
    но иногда полезно иметь отдельный список всех элементов.
    """

    list_display = ['order', 'product', 'quantity', 'price', 'get_total_price']
    list_filter = ['order__created_at']  # Фильтр по дате создания заказа
    search_fields = ['order__order_number', 'product__name']

    # Метод для отображения общей стоимости элемента в админке
    def get_total_price(self, obj):
        """
        Вычисляем и отображаем общую стоимость элемента заказа.
        obj - это объект OrderItem.
        """
        return obj.get_total_price()

    # Устанавливаем короткое описание для колонки
    get_total_price.short_description = 'Ընդհանուր գին'
