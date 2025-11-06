import allure
import pytest
from pages.main_page import MainPage
from pages.feed_page import FeedPage
from pages.ingredient_modal import IngredientModal
from urls import PAGES, URL_PARTS


@allure.feature("Основная функциональность")
class TestMainFunctionality:
    @allure.title("Переход по клику на 'Конструктор'")
    def test_navigate_to_constructor(self, driver):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.click_feed_button()
        assert feed_page.is_on_feed_page(), "Не удалось перейти на ленту заказов"

        main_page.click_constructor_button()
        assert main_page.wait_for_url_contains(URL_PARTS["domain"]), f"URL не содержит '{URL_PARTS['domain']}'"
        assert main_page.is_on_main_page(), "Не удалось вернуться на главную страницу"

    @allure.title("Переход по клику на раздел 'Лента заказов'")
    def test_navigate_to_feed(self, driver):
        main_page = MainPage(driver)
        feed_page = FeedPage(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.click_feed_button()
        assert feed_page.wait_for_url_contains(URL_PARTS["feed"]), f"URL не содержит '{URL_PARTS['feed']}'"
        assert feed_page.is_on_feed_page(), "Не удалось перейти на страницу ленты заказов"

    @allure.title("Открытие модального окна при клике на ингредиент")
    def test_ingredient_modal_opens(self, driver):
        main_page = MainPage(driver)
        modal = IngredientModal(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.click_first_ingredient()
        assert modal.is_modal_opened(), "Модальное окно не открылось после клика на ингредиент"
        assert modal.get_modal_title() == "Детали ингредиента", "Заголовок модального окна не соответствует ожидаемому"
        assert modal.get_ingredient_name(), "Название ингредиента не отображается в модальном окне"
        assert modal.is_ingredient_image_visible(), "Изображение ингредиента не отображается"

    @allure.title("Закрытие модального окна по крестику")
    def test_ingredient_modal_closes(self, driver):
        main_page = MainPage(driver)
        modal = IngredientModal(driver)

        main_page.open_main_page(PAGES["main"])
        main_page.click_first_ingredient()
        assert modal.is_modal_opened(), "Модальное окно не открылось"
        modal.click_close_button()
        assert modal.is_modal_closed(), "Модальное окно не закрылось после клика на крестик"

    @allure.title("Увеличение счётчика при добавлении ингредиента")
    def test_ingredient_counter_increases(self, driver):
        main_page = MainPage(driver)
        main_page.open_main_page(PAGES["main"])

        initial_counter = main_page.get_first_ingredient_counter()
        assert initial_counter == 0, f"Начальный счётчик должен быть 0, получено: {initial_counter}"

        main_page.drag_ingredient_to_constructor()
        main_page.wait_for_counter_value("2", timeout=10)
        assert main_page.is_ingredient_counter_visible(), "Счётчик ингредиента не отображается после добавления"

        counter_text = main_page.get_first_ingredient_counter_text()
        assert counter_text == "2", f"Счётчик должен показывать '2' для булки, получено: '{counter_text}'"