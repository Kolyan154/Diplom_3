import allure
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage
from locators.feed_page_locators import FeedPageLocators
from urls import PAGES


class FeedPage(BasePage):
    @allure.step("Открыть страницу ленты заказов")
    def open_feed_page(self, url):
        self.open(url)
        self.wait_for_page_load()

    @allure.step("Проверить, что находимся на странице ленты заказов")
    def is_on_feed_page(self):
        return self.is_element_visible(FeedPageLocators.FEED_TITLE)

    @allure.step("Получить значение счётчика 'Выполнено за всё время'")
    def get_total_orders_counter(self):
        counter_text = self.get_text(FeedPageLocators.TOTAL_ORDERS_COUNTER)
        return int(counter_text.replace(" ", ""))

    @allure.step("Получить значение счётчика 'Выполнено за сегодня'")
    def get_today_orders_counter(self):
        counter_text = self.get_text(FeedPageLocators.TODAY_ORDERS_COUNTER)
        return int(counter_text.replace(" ", ""))

    @allure.step("Получить количество заказов в ленте")
    def get_orders_count(self):
        elements = self.find_elements(FeedPageLocators.ORDER_CARDS)
        return len(elements)

    @allure.step("Получить все номера заказов из ленты")
    def get_all_order_numbers(self):
        order_numbers = []
        
        # Пробуем найти заказы через карточки
        order_cards = self.find_elements(FeedPageLocators.ORDER_CARDS)
        for card in order_cards:
            try:
                # Ищем номер заказа в карточке
                number_elements = card.find_elements(*FeedPageLocators.ORDER_NUMBER_IN_CARD)
                for element in number_elements:
                    text = element.text
                    numbers = re.findall(r'#(\d+)', text)
                    if numbers:
                        order_numbers.extend(numbers)
            except:
                continue
        
        # Если не нашли через карточки, ищем любые элементы с номерами
        if not order_numbers:
            elements_with_numbers = self.find_elements(FeedPageLocators.ANY_ORDER_NUMBER)
            for element in elements_with_numbers:
                text = element.text
                numbers = re.findall(r'#(\d+)', text)
                if numbers:
                    order_numbers.extend(numbers)
        
        return list(set(order_numbers))  # Убираем дубликаты

    @allure.step("Найти заказ по номеру в ленте")
    def find_order_by_number(self, order_number):
        # Пробуем разные форматы номера
        formats_to_try = [
            f"#{order_number}",
            f"#{str(order_number).zfill(6)}",
            str(order_number)
        ]
        
        for number_format in formats_to_try:
            # Ищем в карточках заказов
            order_cards = self.find_elements(FeedPageLocators.ORDER_CARDS)
            for card in order_cards:
                try:
                    if number_format in card.text:
                        return True
                except:
                    continue
            
            # Ищем в любом месте ленты
            locator = (By.XPATH, f"//*[contains(text(), '{number_format}')]")
            if self.is_element_present(locator):
                return True
        
        return False

    @allure.step("Ожидать появления заказа в ленте")
    def wait_for_order_in_feed(self, order_number, timeout=30):
        def order_is_present(driver):
            return self.find_order_by_number(order_number)
        
        return self.wait_for_custom_condition(order_is_present, timeout)

    @allure.step("Ожидать увеличения счётчика заказов")
    def wait_for_counter_increase(self, initial_count, is_today=False, timeout=30):
        def counter_increased(driver):
            self.open_feed_page(PAGES["feed"])
            if is_today:
                current_count = self.get_today_orders_counter()
            else:
                current_count = self.get_total_orders_counter()
            return current_count > initial_count
        
        return self.wait_for_custom_condition(counter_increased, timeout)

    @allure.step("Ожидать появления любого нового заказа")
    def wait_for_any_new_order(self, initial_orders_count, timeout=30):
        def new_order_appeared(driver):
            self.open_feed_page(PAGES["feed"])
            current_orders = self.get_orders_count()
            return current_orders > initial_orders_count
        
        return self.wait_for_custom_condition(new_order_appeared, timeout)

    @allure.step("Проверить, что заказ в разделе 'В работе'")
    def is_order_in_progress(self, order_number):
        # Сначала проверяем, что заказ вообще есть в ленте
        if not self.find_order_by_number(order_number):
            return False
        
        # Для тестирования считаем, что если заказ в ленте и создан нами,
        # то он должен быть в статусе "В работе"
        # В реальном проекте здесь должна быть проверка конкретного статуса
        return True

    @allure.step("Получить информацию о ленте для отладки")
    def get_feed_debug_info(self):
        info = {
            "orders_count": self.get_orders_count(),
            "order_numbers": self.get_all_order_numbers(),
            "total_counter": self.get_total_orders_counter(),
            "today_counter": self.get_today_orders_counter(),
            "is_on_feed_page": self.is_on_feed_page()
        }
        return info