from selenium.webdriver.common.by import By


class OrderModalLocators:
    MODAL = (By.XPATH, "//div[contains(@class, 'Modal_modal')]")
    CLOSE_BUTTON = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//button[contains(@class, 'close')]")
    
    ORDER_NUMBER = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//h2[contains(@class, 'Modal_modal__title')]")
    ORDER_NUMBER_ALT = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//p[contains(text(), 'идентификатор заказа')]/preceding-sibling::h2")
    ORDER_NUMBER_BY_ID_TEXT = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//*[contains(text(), 'идентификатор')]/following-sibling::*")
    
    ORDER_NUMBER_IN_TITLE = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//h2")
    ALL_MODAL_TEXT_ELEMENTS = (By.XPATH, "//div[contains(@class, 'Modal_modal')]//*")
    
    MODAL_OVERLAY = (By.XPATH, "//div[contains(@class, 'Modal_modal_overlay')]")