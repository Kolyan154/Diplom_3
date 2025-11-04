import allure
import pytest
from pages.main_page import MainPage
from pages.feed_page import FeedPage
from urls import PAGES


@allure.feature("Лента заказов")
class TestOrderFeed:
    @allure.title("Счётчик 'Выполнено за всё время' увеличивается")
    def test_total_counter_increases(self, driver, user_with_order):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.login(user_with_order["user_data"]["email"], user_with_order["user_data"]["password"])

        feed_page.open_feed_page(PAGES["feed"])
        initial_total = feed_page.get_total_orders_counter()

        api = user_with_order["api"]
        response = api.create_order_with_random_ingredients(user_with_order["token"])
        assert response.status_code == 200, f"Не удалось создать заказ: {response.text}"
        order_number = response.json().get("order", {}).get("number")
        
        allure.attach(f"Создан заказ №{order_number}", name="order_created")

        # Ждём обновления счётчика
        feed_page.wait_for_counter_increase(initial_total, is_today=False, timeout=30)

        feed_page.open_feed_page(PAGES["feed"])
        new_total = feed_page.get_total_orders_counter()

        assert new_total > initial_total, f"Счётчик не увеличился. Было: {initial_total}, стало: {new_total}"

    @allure.title("Счётчик 'Выполнено за сегодня' увеличивается")
    def test_today_counter_increases(self, driver, user_with_order):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.login(user_with_order["user_data"]["email"], user_with_order["user_data"]["password"])

        feed_page.open_feed_page(PAGES["feed"])
        initial_today = feed_page.get_today_orders_counter()

        api = user_with_order["api"]
        response = api.create_order_with_random_ingredients(user_with_order["token"])
        assert response.status_code == 200, f"Не удалось создать заказ: {response.text}"
        order_number = response.json().get("order", {}).get("number")
        
        allure.attach(f"Создан заказ №{order_number}", name="order_created")

        # Ждём обновления счётчика
        feed_page.wait_for_counter_increase(initial_today, is_today=True, timeout=30)

        feed_page.open_feed_page(PAGES["feed"])
        new_today = feed_page.get_today_orders_counter()

        assert new_today > initial_today, f"Счётчик не увеличился. Было: {initial_today}, стало: {new_today}"

    @allure.title("Заказ появляется в ленте заказов")
    def test_order_appears_in_progress(self, driver, user_with_order):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.login(user_with_order["user_data"]["email"], user_with_order["user_data"]["password"])

        # Получаем отладочную информацию о ленте
        feed_page.open_feed_page(PAGES["feed"])
        debug_info = feed_page.get_feed_debug_info()
        allure.attach(f"Начальное состояние ленты: {debug_info}", name="initial_feed_state")

        api = user_with_order["api"]
        response = api.create_order_with_random_ingredients(user_with_order["token"])
        assert response.status_code == 200, f"Не удалось создать заказ: {response.text}"
        order_number = response.json().get("order", {}).get("number")
        
        allure.attach(f"Создан заказ №{order_number}", name="order_created")

        # Ждём появления заказа в ленте
        assert feed_page.wait_for_order_in_feed(order_number, timeout=30), f"Заказ #{order_number} не появился в ленте"

        # Получаем финальную отладочную информацию
        feed_page.open_feed_page(PAGES["feed"])
        final_debug_info = feed_page.get_feed_debug_info()
        allure.attach(f"Финальное состояние ленты: {final_debug_info}", name="final_feed_state")

        # Финальная проверка
        assert feed_page.find_order_by_number(order_number), f"Заказ #{order_number} не найден в ленте"