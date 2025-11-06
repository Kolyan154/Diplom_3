from selenium.webdriver.common.by import By


class IngredientModalLocators:
    MODAL = (By.XPATH, "//section[contains(@class, 'Modal_modal')]")
    MODAL_TITLE = (By.XPATH, "//h2[text()='Детали ингредиента']")
    INGREDIENT_NAME = (By.XPATH, "//h2[text()='Детали ингредиента']/following-sibling::p")
    INGREDIENT_IMAGE = (By.XPATH, "//section[contains(@class, 'Modal_modal')]//img")
    CLOSE_BUTTON = (By.CSS_SELECTOR, "section[class*='Modal_modal'] button[class*='close']")