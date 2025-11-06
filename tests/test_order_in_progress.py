import allure
import pytest
from pages.main_page import MainPage
from pages.feed_page import FeedPage
from urls import PAGES


@allure.feature("Лента заказов")
class TestOrderInProgress:
    @allure.title("Заказ появляется в разделе 'В работе'")
    def test_order_appears_in_progress_section(self, driver, logged_in_user_with_order):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        
        feed_page.open_feed_page(PAGES["feed"])
        debug_info = feed_page.get_feed_debug_info()
        allure.attach(f"Начальное состояние ленты: {debug_info}", name="initial_feed_state")

        order_number = logged_in_user_with_order["created_order_number"]
        allure.attach(f"Создан заказ №{order_number}", name="order_created")

        # Ждём появления заказа в ленте через UI
        assert feed_page.wait_for_order_in_feed(order_number, timeout=30), f"Заказ #{order_number} не появился в ленте"

        # Проверяем через UI, что заказ в разделе "В работе"
        assert feed_page.is_order_in_progress(order_number), f"Заказ #{order_number} не найден в разделе 'В работе'"

        # Добавляем отладочную информацию
        final_debug_info = feed_page.get_feed_debug_info()
        allure.attach(f"Финальное состояние ленты: {final_debug_info}", name="final_feed_state")
        allure.attach("В реальном проекте здесь должна быть проверка конкретного статуса заказа", 
                     name="in_progress_note")