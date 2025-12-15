# -*- coding: utf-8 -*-
"""
URL-МАРШРУТЫ ДЛЯ ПРИЛОЖЕНИЯ SHOP

Этот файл определяет URL-маршруты (пути) для нашего магазина.
URL-маршрут связывает адрес страницы (URL) с функцией view.

Когда пользователь открывает URL в браузере, Django:
1. Ищет совпадение в этом файле
2. Вызывает соответствующую функцию view
3. View возвращает HTML-страницу

Пример: Пользователь открывает http://127.0.0.1:8000/
         Django находит path('', views.home) и вызывает функцию home()
"""

from django.urls import path
from . import views

# app_name используется для namespace (пространства имен) URL-ов
# Это позволяет ссылаться на URL как 'shop:home' вместо просто 'home'
# Полезно, когда в проекте несколько приложений с похожими именами URL
app_name = 'shop'

# urlpatterns - это список всех URL-маршрутов приложения
urlpatterns = [
    # Главная страница магазина
    # path('', ...) означает корневой URL (главная страница)
    # name='home' - имя маршрута, по которому можно на него ссылаться в шаблонах
    # В шаблоне: {% url 'shop:home' %}
    path('', views.home, name='home'),

    # Страница со списком всех товаров (каталог)
    # URL: http://127.0.0.1:8000/products/
    # В шаблоне: {% url 'shop:product_list' %}
    path('products/', views.product_list, name='product_list'),

    # Детальная страница товара
    # <int:pk> - это динамический параметр, который принимает целое число (ID товара)
    # Например: /product/1/ или /product/5/
    # pk (primary key) автоматически передается в функцию views.product_detail(request, pk)
    # В шаблоне: {% url 'shop:product_detail' product.pk %}
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # =================================================================
    # МАРШРУТЫ ДЛЯ КОРЗИНЫ И ОФОРМЛЕНИЯ ЗАКАЗА
    # =================================================================

    # Добавление товара в корзину
    # POST-запрос из формы на странице товара
    # URL: /cart/add/5/ (где 5 - ID товара)
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),

    # Удаление товара из корзины
    # POST-запрос из формы на странице корзины
    # URL: /cart/remove/5/
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    # Обновление количества товара в корзине
    # POST-запрос из формы на странице корзины
    # URL: /cart/update/5/
    path('cart/update/<int:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),

    # Просмотр корзины
    # GET-запрос для отображения страницы корзины с формой оформления
    # URL: /cart/
    path('cart/', views.view_cart, name='view_cart'),

    # Оформление заказа (checkout)
    # POST-запрос из формы на странице корзины
    # Создает Order и OrderItem в базе данных, очищает корзину
    # URL: /checkout/
    path('checkout/', views.checkout, name='checkout'),

    # Страница успешного заказа
    # Показывается после успешного оформления заказа
    # URL: /order/success/15/ (где 15 - ID созданного заказа)
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
]
