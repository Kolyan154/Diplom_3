import allure
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage
from locators.main_page_locators import MainPageLocators
from locators.order_modal_locators import OrderModalLocators


class MainPage(BasePage):
    @allure.step("Открыть главную страницу")
    def open_main_page(self, url):
        self.open(url)
        self.wait_for_page_load()

    @allure.step("Кликнуть на кнопку 'Конструктор'")
    def click_constructor_button(self):
        self.click_element(MainPageLocators.CONSTRUCTOR_BUTTON)

    @allure.step("Кликнуть на кнопку 'Лента Заказов'")
    def click_feed_button(self):
        self.click_element(MainPageLocators.FEED_BUTTON)

    @allure.step("Кликнуть на первый ингредиент")
    def click_first_ingredient(self):
        self.click_element(MainPageLocators.FIRST_BUN)

    @allure.step("Перетащить ингредиент в конструктор")
    def drag_ingredient_to_constructor(self):
        self.drag_and_drop(MainPageLocators.FIRST_BUN, MainPageLocators.DROP_TARGET)

    @allure.step("Получить значение счётчика первого ингредиента")
    def get_first_ingredient_counter(self):
        if self.is_element_visible(MainPageLocators.FIRST_INGREDIENT_COUNTER, timeout=2):
            counter_text = self.get_text(MainPageLocators.FIRST_INGREDIENT_COUNTER)
            return int(counter_text) if counter_text else 0
        return 0

    @allure.step("Проверить видимость счётчика ингредиента")
    def is_ingredient_counter_visible(self):
        return self.is_element_visible(MainPageLocators.FIRST_INGREDIENT_COUNTER, timeout=5)

    @allure.step("Получить текст счётчика первого ингредиента")
    def get_first_ingredient_counter_text(self):
        return self.get_text(MainPageLocators.FIRST_INGREDIENT_COUNTER)

    @allure.step("Ожидать появления счётчика с нужным значением")
    def wait_for_counter_value(self, expected_value, timeout=10):
        self.wait_for_text_in_element(MainPageLocators.FIRST_INGREDIENT_COUNTER, expected_value, timeout)

    @allure.step("Проверить, что находимся на главной странице")
    def is_on_main_page(self):
        return self.is_element_visible(MainPageLocators.BUN_TAB)

    @allure.step("Авторизоваться пользователем")
    def login(self, email, password):
        self.click_element(MainPageLocators.LOGIN_BUTTON)
        self.wait_for_page_load()
        self.input_text(MainPageLocators.EMAIL_INPUT, email)
        self.input_text(MainPageLocators.PASSWORD_INPUT, password)
        self.click_element(MainPageLocators.LOGIN_SUBMIT_BUTTON)
        self.wait_for_custom_condition(
            lambda d: self.is_element_visible(MainPageLocators.AUTH_SUCCESS_INDICATOR),
            timeout=10
        )
        self.wait_for_page_load()

    @allure.step("Проверить, что пользователь авторизован")
    def is_user_logged_in(self):
        return self.is_element_visible(MainPageLocators.AUTH_SUCCESS_INDICATOR)

    @allure.step("Создать заказ через UI")
    def create_order_ui(self):
        if not self.is_user_logged_in():
            raise Exception("Пользователь не авторизован для создания заказа")

        self.drag_and_drop(MainPageLocators.FIRST_BUN, MainPageLocators.DROP_TARGET)
        self.wait_for_ingredient_added()

        self.drag_and_drop(MainPageLocators.FIRST_SAUCE, MainPageLocators.DROP_TARGET)
        self.wait_for_ingredient_added()

        self.drag_and_drop(MainPageLocators.FIRST_MAIN, MainPageLocators.DROP_TARGET)
        self.wait_for_ingredient_added()

        self.wait_for_element_clickable(MainPageLocators.CREATE_ORDER_BUTTON, timeout=5)

        self.click_element(MainPageLocators.CREATE_ORDER_BUTTON)

        self.wait_for_order_modal()
        order_number = self.get_order_number_from_modal()
        self.close_order_modal_safe()
        return order_number

    @allure.step("Ожидать добавления ингредиента")
    def wait_for_ingredient_added(self, timeout=3):
        return self.wait_for_element_visible(MainPageLocators.CREATE_ORDER_BUTTON, timeout=timeout)

    @allure.step("Ожидать появления модального окна заказа")
    def wait_for_order_modal(self, timeout=20):
        return self.wait_for_custom_condition(
            lambda d: self.is_element_visible(OrderModalLocators.MODAL),
            timeout=timeout
        )

    @allure.step("Получить номер заказа из модального окна")
    def get_order_number_from_modal(self):
        try:
            self.wait_for_element_visible(OrderModalLocators.MODAL, timeout=10)
            order_number = self._extract_order_number_from_modal()
            if order_number:
                return order_number
            order_number = self._find_order_number_alternative()
            if order_number:
                return order_number
        except Exception as e:
            allure.attach(f"Ошибка при получении номера заказа: {e}", name="order_number_error")
        return None

    def _extract_order_number_from_modal(self):
        try:
            order_elements = self.find_elements(OrderModalLocators.ORDER_NUMBER_BY_ID_TEXT)
            if order_elements:
                order_text = order_elements[0].text
                numbers = re.findall(r'\d+', order_text)
                if numbers:
                    return numbers[0]
        except:
            pass
        
        try:
            modal_text = self.get_text(OrderModalLocators.MODAL)
            numbers = re.findall(r'\d+', modal_text)
            if numbers:
                return max(numbers, key=lambda x: int(x))
        except:
            pass
        
        return None

    def _find_order_number_alternative(self):
        try:
            title_elements = self.find_elements(OrderModalLocators.ORDER_NUMBER_IN_TITLE)
            for element in title_elements:
                numbers = re.findall(r'\d+', element.text)
                if numbers:
                    return numbers[0]
        except:
            pass
        
        try:
            all_text_elements = self.find_elements(OrderModalLocators.ALL_MODAL_TEXT_ELEMENTS)
            for element in all_text_elements:
                if element.text.strip():
                    numbers = re.findall(r'\d+', element.text)
                    if numbers and len(numbers[0]) >= 4:
                        return numbers[0]
        except:
            pass
        
        return None

    @allure.step("Безопасное закрытие модального окна")
    def close_order_modal_safe(self):
        try:
            self.click_element(OrderModalLocators.CLOSE_BUTTON)
        except:
            try:
                self.click_element(OrderModalLocators.MODAL_OVERLAY)
            except:
                pass