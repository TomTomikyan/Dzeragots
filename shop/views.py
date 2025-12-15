# -*- coding: utf-8 -*-
"""
ПРЕДСТАВЛЕНИЯ (VIEWS) ДЛЯ МАГАЗИНА "ДЗЕРАГОРЦ"

Views (представления) - это функции, которые обрабатывают HTTP-запросы от пользователя.
Когда пользователь открывает страницу, Django вызывает соответствующую функцию view.

Функция view:
1. Получает request (запрос) от пользователя
2. Обрабатывает данные, делает запросы к базе данных
3. Возвращает response (ответ) - обычно это HTML-страница

Основной паттерн Django: URL → View → Template
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from decimal import Decimal
from datetime import datetime
from .models import Product, Order, OrderItem


def home(request):
    """
    Представление для главной страницы магазина.

    Параметры:
    - request: объект HttpRequest, содержащий информацию о запросе пользователя
               (какая страница запрошена, данные формы, cookies, сессия и т.д.)

    Возвращает:
    - HttpResponse: ответ сервера с HTML-страницей

    Процесс работы:
    1. Получаем все активные товары из базы данных
    2. Ограничиваем выборку первыми 6 товарами для главной страницы
    3. Передаем список товаров в шаблон через контекст
    4. Функция render() объединяет шаблон с данными и возвращает HTML
    """

    # Запрос к базе данных: получить все товары, где is_active=True
    # [:6] - срез списка, берем только первые 6 товаров
    # Это аналог SQL: SELECT * FROM product WHERE is_active=1 LIMIT 6
    featured_products = Product.objects.filter(is_active=True)[:4]

    # Контекст - это словарь с данными, которые будут доступны в шаблоне
    # Ключ словаря становится переменной в шаблоне
    context = {
        'products': featured_products,  # Передаем товары в шаблон
    }

    # render() - функция, которая:
    # 1. Загружает шаблон 'shop/home.html'
    # 2. Подставляет в него данные из контекста
    # 3. Возвращает готовую HTML-страницу как HttpResponse
    return render(request, 'shop/home.html', context)


def product_list(request):
    """
    Представление для страницы со списком всех товаров.

    Эта функция отображает полный каталог товаров магазина.
    В отличие от главной страницы, здесь показываются ВСЕ активные товары,
    а не только первые 6.

    Параметры:
    - request: объект HttpRequest с информацией о запросе

    Возвращает:
    - HttpResponse: HTML-страница со списком всех товаров

    Логика работы:
    1. Делаем запрос к базе данных для получения всех активных товаров
    2. Django ORM автоматически преобразует это в SQL-запрос
    3. Результат передается в шаблон через контекст
    4. В шаблоне мы можем итерировать по списку товаров и отображать каждый
    """

    # Получаем все активные товары из базы данных
    # filter(is_active=True) - выбираем только товары, где поле is_active = True
    # Это SQL: SELECT * FROM shop_product WHERE is_active = 1
    # order_by('-created_at') - сортируем по дате создания (новые сначала)
    # Минус '-' означает обратную сортировку (DESC в SQL)
    products = Product.objects.filter(is_active=True).order_by('-created_at')

    # Подготавливаем контекст - словарь с данными для шаблона
    context = {
        'products': products,  # Список всех товаров
        'products_count': products.count(),  # Количество товаров (для отображения)
    }

    # Рендерим шаблон product_list.html с данными из контекста
    return render(request, 'shop/product_list.html', context)


def product_detail(request, pk):
    """
    Представление для детальной страницы одного товара.

    Эта функция отображает подробную информацию о конкретном товаре:
    - Название
    - Полное описание
    - Цену
    - Изображение
    - Количество на складе

    Параметры:
    - request: объект HttpRequest
    - pk: Primary Key (первичный ключ) товара - его ID в базе данных
          Этот параметр приходит из URL, например: /product/5/
          где 5 - это pk товара

    Возвращает:
    - HttpResponse: HTML-страница с деталями товара
    - Если товар не найден, возвращает страницу 404

    Примечание:
    get_object_or_404() - это удобная функция Django, которая:
    1. Пытается найти объект в базе данных по заданным параметрам
    2. Если объект найден - возвращает его
    3. Если не найден - автоматически возвращает HTTP 404 (страница не найдена)

    Это лучше, чем делать try/except для Product.objects.get(),
    потому что код получается чище и короче.
    """

    # Получаем товар из базы данных по его ID (pk)
    # Если товар с таким ID не существует, пользователь увидит страницу 404
    # SQL: SELECT * FROM shop_product WHERE id = pk LIMIT 1
    product = get_object_or_404(Product, pk=pk, is_active=True)

    # Важно! Мы также проверяем is_active=True, чтобы неактивные товары
    # не отображались даже если кто-то знает их ID

    # Можно добавить дополнительную логику, например:
    # - Получить похожие товары той же категории
    # - Посчитать количество просмотров
    # - Проверить наличие на складе и т.д.

    # Контекст для шаблона
    context = {
        'product': product,  # Передаем объект товара в шаблон
    }

    # Рендерим шаблон детальной страницы товара
    return render(request, 'shop/product_detail.html', context)


# ============================================================================
# ФУНКЦИИ ДЛЯ РАБОТЫ С КОРЗИНОЙ (CART FUNCTIONALITY)
# ============================================================================


def add_to_cart(request, product_id):
    """
    Добавление товара в корзину (сессию).

    ЧТО ТАКОЕ СЕССИЯ (SESSION):
    ---------------------------
    Сессия - это способ хранения данных о конкретном пользователе между запросами.
    В Django сессии хранятся в базе данных (таблица django_session) и связываются
    с пользователем через cookie с уникальным session_id.

    КАК РАБОТАЕТ request.session:
    -----------------------------
    1. request.session - это словарь (dict), в котором можно хранить любые данные
    2. Django автоматически сохраняет изменения в базу данных после каждого запроса
    3. Данные сессии доступны во всех представлениях для этого пользователя
    4. Сессия привязана к браузеру пользователя через cookie

    СТРУКТУРА КОРЗИНЫ В СЕССИИ:
    ---------------------------
    request.session['cart'] = {
        '1': {'product_id': 1, 'name': 'Товар 1', 'price': '5000', 'quantity': 2},
        '3': {'product_id': 3, 'name': 'Товар 3', 'price': '3000', 'quantity': 1},
    }
    - Ключ словаря - это ID товара (строка)
    - Значение - информация о товаре и количестве

    Параметры:
    - request: объект HttpRequest
    - product_id: ID товара, который нужно добавить в корзину

    Логика работы:
    1. Получаем товар из базы данных
    2. Проверяем наличие на складе
    3. Получаем текущую корзину из сессии (или создаем новую)
    4. Добавляем/обновляем товар в корзине
    5. Сохраняем корзину обратно в сессию
    6. Перенаправляем пользователя обратно на страницу товара
    """

    # Шаг 1: Получаем товар из базы данных
    # get_object_or_404 вернет 404 страницу, если товар не найден
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    # Шаг 2: Проверяем наличие товара на складе
    if product.stock <= 0:
        # Если товара нет в наличии, показываем сообщение об ошибке
        # messages - это встроенная система Django для показа уведомлений пользователю
        messages.error(request, f'Ներողություն, "{product.name}" չկա պահեստում')
        return redirect('shop:product_detail', pk=product_id)

    # Шаг 3: Получаем корзину из сессии
    # request.session.get('cart', {}) - получить значение 'cart' из сессии,
    # если его нет - вернуть пустой словарь {}
    cart = request.session.get('cart', {})

    # Шаг 4: Преобразуем product_id в строку, т.к. ключи словаря в JSON (сессии) должны быть строками
    product_id_str = str(product_id)

    # Шаг 5: Проверяем, есть ли уже этот товар в корзине
    if product_id_str in cart:
        # Если товар уже в корзине - увеличиваем количество на 1
        current_quantity = cart[product_id_str]['quantity']
        new_quantity = current_quantity + 1

        # Проверяем, не превышает ли новое количество запас на складе
        if new_quantity > product.stock:
            messages.warning(
                request,
                f'Ներողություն, պահեստում կա միայն {product.stock} հատ "{product.name}"'
            )
            return redirect('shop:product_detail', pk=product_id)

        # Обновляем количество в корзине
        cart[product_id_str]['quantity'] = new_quantity
        messages.success(request, f'"{product.name}" քանակը թարմացվել է զամբյուղում')
    else:
        # Если товара нет в корзине - добавляем его
        # Сохраняем всю информацию о товаре в корзине,
        # чтобы не делать лишние запросы к базе данных при отображении корзины
        cart[product_id_str] = {
            'product_id': product.id,
            'name': product.name,
            'price': str(product.price),  # Decimal конвертируем в строку для JSON
            'quantity': 1,
            'image_url': product.image.url if product.image else None,
        }
        messages.success(request, f'"{product.name}" ավելացվել է զամբյուղին')

    # Шаг 6: Сохраняем обновленную корзину в сессию
    request.session['cart'] = cart

    # Шаг 7: ВАЖНО! Помечаем сессию как измененную
    # Это необходимо, когда мы изменяем вложенные объекты (словари, списки)
    # Django не всегда автоматически отслеживает такие изменения
    request.session.modified = True

    # Шаг 8: Перенаправляем пользователя обратно на страницу товара
    return redirect('shop:product_detail', pk=product_id)


def remove_from_cart(request, product_id):
    """
    Удаление товара из корзины.

    ЛОГИКА УДАЛЕНИЯ ИЗ СЕССИИ:
    --------------------------
    1. Получаем корзину из сессии
    2. Проверяем наличие товара в корзине
    3. Удаляем товар из словаря корзины
    4. Сохраняем изменения в сессию

    Параметры:
    - request: объект HttpRequest
    - product_id: ID товара для удаления

    Возвращает:
    - Перенаправление на страницу корзины
    """

    # Получаем корзину из сессии
    cart = request.session.get('cart', {})

    # Преобразуем ID в строку
    product_id_str = str(product_id)

    # Проверяем, есть ли товар в корзине
    if product_id_str in cart:
        # Сохраняем имя товара для сообщения
        product_name = cart[product_id_str]['name']

        # Удаляем товар из корзины
        # del - оператор Python для удаления элемента из словаря
        del cart[product_id_str]

        # Сохраняем изменения в сессию
        request.session['cart'] = cart
        request.session.modified = True

        # Показываем сообщение об успешном удалении
        messages.success(request, f'"{product_name}" հեռացվել է զամբյուղից')
    else:
        # Если товара нет в корзине - показываем предупреждение
        messages.warning(request, 'Այս ապրանքը չի գտնվել զամբյուղում')

    # Перенаправляем на страницу корзины
    return redirect('shop:view_cart')


def update_cart_quantity(request, product_id):
    """
    Обновление количества товара в корзине.

    ОБРАБОТКА POST-ДАННЫХ:
    ----------------------
    request.POST - это словарь с данными из HTML-формы
    request.POST.get('quantity') - получаем значение поля 'quantity' из формы

    Параметры:
    - request: объект HttpRequest
    - product_id: ID товара

    Логика:
    1. Получаем новое количество из POST-данных
    2. Валидируем количество (должно быть >= 1)
    3. Проверяем наличие на складе
    4. Обновляем количество в корзине
    """

    if request.method == 'POST':
        # Получаем новое количество из формы
        try:
            new_quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            messages.error(request, 'Անվավեր քանակ')
            return redirect('shop:view_cart')

        # Проверяем, что количество >= 1
        if new_quantity < 1:
            messages.error(request, 'Քանակը պետք է լինի առնվազն 1')
            return redirect('shop:view_cart')

        # Получаем товар из базы данных для проверки наличия
        product = get_object_or_404(Product, pk=product_id, is_active=True)

        # Проверяем наличие на складе
        if new_quantity > product.stock:
            messages.error(
                request,
                f'Ներողություն, պահեստում կա միայն {product.stock} հատ "{product.name}"'
            )
            return redirect('shop:view_cart')

        # Получаем корзину из сессии
        cart = request.session.get('cart', {})
        product_id_str = str(product_id)

        # Обновляем количество
        if product_id_str in cart:
            cart[product_id_str]['quantity'] = new_quantity
            request.session['cart'] = cart
            request.session.modified = True
            messages.success(request, f'"{product.name}" քանակը թարմացվել է')
        else:
            messages.error(request, 'Ապրանքը չի գտնվել զամբյուղում')

    return redirect('shop:view_cart')


def view_cart(request):
    """
    Отображение страницы корзины.

    ПОДГОТОВКА ДАННЫХ ДЛЯ ШАБЛОНА:
    ------------------------------
    1. Получаем корзину из сессии
    2. Для каждого товара в корзине:
       - Получаем актуальные данные из базы (цена, наличие могли измениться)
       - Вычисляем стоимость позиции (цена × количество)
    3. Вычисляем общую сумму заказа
    4. Передаем все данные в шаблон

    Возвращает:
    - HTML-страницу корзины с формой оформления заказа
    """

    # Получаем корзину из сессии
    cart = request.session.get('cart', {})

    # Список для хранения детальной информации о товарах в корзине
    cart_items = []

    # Переменная для подсчета общей суммы
    total_price = Decimal('0.00')

    # Обрабатываем каждый товар в корзине
    for product_id_str, item_data in cart.items():
        try:
            # Получаем актуальную информацию о товаре из базы данных
            # Это важно, т.к. цена или наличие могли измениться с момента добавления в корзину
            product = Product.objects.get(pk=item_data['product_id'], is_active=True)

            # Преобразуем цену в Decimal для точных денежных расчетов
            price = Decimal(str(product.price))
            quantity = item_data['quantity']

            # Вычисляем стоимость этой позиции (цена × количество)
            subtotal = price * quantity

            # Добавляем к общей сумме
            total_price += subtotal

            # Формируем словарь с информацией о товаре для шаблона
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })

        except Product.DoesNotExist:
            # Если товар был удален из базы данных, пропускаем его
            # В будущем можно добавить автоматическую очистку таких товаров из корзины
            continue

    # Подготавливаем контекст для шаблона
    context = {
        'cart_items': cart_items,  # Список товаров в корзине
        'total_price': total_price,  # Общая сумма заказа
        'cart_count': len(cart_items),  # Количество позиций в корзине
    }

    return render(request, 'shop/cart.html', context)


def checkout(request):
    """
    ОФОРМЛЕНИЕ ЗАКАЗА - САМОЕ КРИТИЧНОЕ ПРЕДСТАВЛЕНИЕ.

    ЧТО ПРОИСХОДИТ ПРИ CHECKOUT:
    ----------------------------
    1. Получаем данные покупателя из POST-формы (имя, телефон, адрес)
    2. Валидируем данные (проверяем заполнение обязательных полей)
    3. Создаем объект Order (заказ) в базе данных
    4. Для каждого товара в корзине создаем OrderItem (позицию заказа)
    5. Уменьшаем количество товара на складе (product.stock)
    6. Очищаем корзину в сессии
    7. Перенаправляем на страницу успешного заказа

    ИСПОЛЬЗОВАНИЕ ТРАНЗАКЦИЙ:
    -------------------------
    @transaction.atomic - декоратор, который оборачивает функцию в транзакцию базы данных.

    Что такое транзакция:
    - Это группа операций с базой данных, которые выполняются как одно целое
    - Либо все операции успешны, либо все отменяются (rollback)
    - Это защищает от неконсистентных данных

    Пример: Если при создании заказа произошла ошибка на шаге 3 из 5,
    то все изменения в базе данных отменятся автоматически.

    ПОЧЕМУ ЭТО ВАЖНО:
    -----------------
    Представьте ситуацию:
    1. Создали Order ✓
    2. Создали 2 OrderItem ✓
    3. При создании 3-го OrderItem произошла ошибка ✗
    4. БЕЗ транзакции: в базе будет Order с неполными данными
    5. С транзакцией: все отменится, Order не будет создан

    SELECT FOR UPDATE:
    ------------------
    select_for_update() - блокирует строку в базе данных до конца транзакции.
    Это предотвращает проблему race condition (состояние гонки).

    Пример проблемы БЕЗ select_for_update:
    - Товара на складе: 1 шт
    - Пользователь А начинает оформление (видит stock=1)
    - Пользователь Б начинает оформление (тоже видит stock=1)
    - Оба успешно оформляют, stock становится -1 (ошибка!)

    С select_for_update:
    - Пользователь А блокирует товар
    - Пользователь Б ждет освобождения блокировки
    - Пользователь А завершает (stock=0)
    - Пользователь Б видит stock=0 и получает ошибку
    """

    if request.method != 'POST':
        # Если это не POST-запрос, перенаправляем на корзину
        return redirect('shop:view_cart')

    # Получаем корзину из сессии
    cart = request.session.get('cart', {})

    # Проверяем, что корзина не пуста
    if not cart:
        messages.error(request, 'Ձեր զամբյուղը դատարկ է')
        return redirect('shop:view_cart')

    # Получаем данные из формы
    customer_name = request.POST.get('customer_name', '').strip()
    customer_phone = request.POST.get('customer_phone', '').strip()
    customer_address = request.POST.get('customer_address', '').strip()
    notes = request.POST.get('notes', '').strip()

    # Валидация: проверяем заполнение обязательных полей
    if not customer_name or not customer_phone or not customer_address:
        messages.error(request, 'Խնդրում ենք լրացնել բոլոր պարտադիր դաշտերը')
        return redirect('shop:view_cart')

    # Начинаем транзакцию базы данных
    # Все операции ниже будут выполнены атомарно (все или ничего)
    try:
        with transaction.atomic():
            # ШАГ 1: Создаем объект Order (заказ)
            # Пока не сохраняем в базу, чтобы сначала подсчитать total_price
            order = Order(
                customer_name=customer_name,
                customer_phone=customer_phone,
                customer_address=customer_address,
                notes=notes,
                status='pending',  # Статус "ожидает обработки"
            )

            # Переменная для подсчета общей суммы заказа
            total_price = Decimal('0.00')

            # Список для хранения позиций заказа (создадим после сохранения Order)
            order_items_to_create = []

            # ШАГ 2: Обрабатываем каждый товар в корзине
            for product_id_str, item_data in cart.items():
                # Получаем товар из базы данных С БЛОКИРОВКОЙ
                # select_for_update() блокирует эту строку до конца транзакции
                # Это предотвращает одновременное изменение другими пользователями
                try:
                    product = Product.objects.select_for_update().get(
                        pk=item_data['product_id'],
                        is_active=True
                    )
                except Product.DoesNotExist:
                    raise ValueError(f'Ապրանքը "{item_data["name"]}" այլևս հասանելի չէ')

                quantity = item_data['quantity']

                # Проверяем наличие товара на складе
                if product.stock < quantity:
                    raise ValueError(
                        f'Ներողություն, պահեստում կա միայն {product.stock} հատ '
                        f'"{product.name}"'
                    )

                # Получаем актуальную цену из базы данных
                price = product.price
                subtotal = price * quantity

                # Добавляем к общей сумме
                total_price += subtotal

                # ШАГ 3: Уменьшаем количество на складе
                # Это критично! Если не уменьшить stock, товар можно заказать бесконечно
                product.stock -= quantity
                product.save(update_fields=['stock'])  # Сохраняем только поле stock

                # Сохраняем информацию для создания OrderItem
                order_items_to_create.append({
                    'product': product,
                    'quantity': quantity,
                    'price': price,
                })

            # ШАГ 4: Устанавливаем общую сумму и сохраняем заказ в базу
            order.total_price = total_price
            order.save()  # Теперь у order есть ID

            # ШАГ 5: Создаем позиции заказа (OrderItem)
            # Теперь можем создать OrderItem, т.к. у нас есть order.id
            for item_data in order_items_to_create:
                OrderItem.objects.create(
                    order=order,
                    product=item_data['product'],
                    quantity=item_data['quantity'],
                    price=item_data['price'],
                )

            # ШАГ 6: ВАЖНО! Очищаем корзину в сессии
            # Заказ оформлен, корзина больше не нужна
            request.session['cart'] = {}
            request.session.modified = True

            # ШАГ 7: Показываем сообщение об успехе
            messages.success(
                request,
                f'Շնորհակալություն! Ձեր պատվերը №{order.id} հաջողությամբ ընդունվել է'
            )

            # ШАГ 8: Перенаправляем на страницу успешного заказа
            return redirect('shop:order_success', order_id=order.id)

    except ValueError as e:
        # Если произошла ошибка валидации (нет товара на складе и т.д.)
        # Транзакция автоматически откатится (rollback)
        messages.error(request, str(e))
        return redirect('shop:view_cart')

    except Exception as e:
        # Любая другая ошибка - также откат транзакции
        messages.error(
            request,
            'Սխալ է տեղի ունեցել պատվերի ձևակերպման ժամանակ. Խնդրում ենք փորձել կրկին'
        )
        return redirect('shop:view_cart')


def order_success(request, order_id):
    """
    Страница подтверждения успешного заказа.

    Показывает информацию о заказе:
    - Номер заказа
    - Данные покупателя
    - Список заказанных товаров
    - Общую сумму

    Параметры:
    - request: объект HttpRequest
    - order_id: ID созданного заказа

    Возвращает:
    - HTML-страницу с информацией о заказе
    """

    # Получаем заказ из базы данных
    order = get_object_or_404(Order, pk=order_id)

    # Получаем все позиции этого заказа
    # order.items.all() - это обратная связь (related_name='items' в модели OrderItem)
    # select_related('product') - оптимизация: загружаем связанные Product одним запросом
    order_items = order.items.select_related('product').all()

    # Контекст для шаблона
    context = {
        'order': order,
        'order_items': order_items,
    }

    return render(request, 'shop/order_success.html', context)
