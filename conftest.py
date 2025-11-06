import pytest
import allure
from driver_factory import DriverFactory
from helpers.api_helpers import StellarBurgersAPI
from data import TestData
from pages.login_page import LoginPage


def pytest_addoption(parser):
    parser.addoption(
        "--browser-name",
        action="store",
        default="chrome",
        help="Выбор браузера: chrome или firefox",
    )


@pytest.fixture(scope="function")
def browser_name(request):
    return request.config.getoption("--browser-name")


@pytest.fixture(scope="function")
def driver(request, browser_name):
    allure.dynamic.parameter("Browser", browser_name.upper())
    
    driver = DriverFactory.get_driver(browser_name)
    driver.implicitly_wait(10)
    driver.maximize_window()

    yield driver

    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        allure.attach(
            driver.get_screenshot_as_png(),
            name="screenshot_on_failure",
            attachment_type=allure.attachment_type.PNG,
        )

    driver.quit()


@pytest.fixture(scope="function")
def user_with_order():
    api = StellarBurgersAPI()
    user_data = TestData.generate_user_data()
    
    response = api.create_user(user_data)
    assert response.status_code == 200, f"Не удалось создать пользователя: {response.text}"

    access_token = response.json().get("accessToken")

    yield {"user_data": user_data, "api": api, "token": access_token}

    if access_token:
        api.delete_user(access_token)


@pytest.fixture(scope="function")
def user_with_created_order(user_with_order):
    """Фикстура создания пользователя и заказа через API"""
    api = user_with_order["api"]
    token = user_with_order["token"]
    
    # Создаём заказ через API
    response = api.create_order_with_random_ingredients(token)
    assert response.status_code == 200, f"Не удалось создать заказ: {response.text}"
    
    order_number = response.json().get("order", {}).get("number")
    
    user_with_order["created_order_number"] = order_number
    
    yield user_with_order


@pytest.fixture(scope="function")
def logged_in_user(driver, user_with_order):
    login_page = LoginPage(driver)
    user_data = user_with_order["user_data"]
    
    login_page.open_login_page()
    login_page.login(user_data["email"], user_data["password"])
    
    return user_with_order


@pytest.fixture(scope="function")
def logged_in_user_with_order(driver, user_with_created_order):
    """Фикстура для авторизованного пользователя с созданным заказом"""
    login_page = LoginPage(driver)
    user_data = user_with_created_order["user_data"]
    
    login_page.open_login_page()
    login_page.login(user_data["email"], user_data["password"])
    
    return user_with_created_order


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)