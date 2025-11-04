from selenium.webdriver.common.by import By


class FeedPageLocators:
    FEED_TITLE = (By.XPATH, "//h1[text()='Лента заказов']")
    TOTAL_ORDERS_COUNTER = (By.XPATH, "//p[text()='Выполнено за все время:']/following-sibling::p")
    TODAY_ORDERS_COUNTER = (By.XPATH, "//p[text()='Выполнено за сегодня:']/following-sibling::p")
    
    # Основные локаторы для заказов в ленте
    ORDER_CARDS = (By.XPATH, "//div[contains(@class, 'OrderHistory_listItem')]")
    ORDER_NUMBER_IN_CARD = (By.XPATH, ".//p[contains(@class, 'OrderHistory_text')]")
    ORDER_LINK = (By.XPATH, ".//a[contains(@href, '/feed/')]")
    
    # Секция "В работе"
    ORDERS_IN_PROGRESS_SECTION = (By.XPATH, "//div[contains(@class, 'OrderFeed_orderList')]")
    ORDERS_IN_PROGRESS_LIST = (By.XPATH, "//ul[contains(@class, 'OrderFeed_orderList')]/li")
    
    # локаторы для поиска номеров заказов
    ANY_ORDER_NUMBER = (By.XPATH, "//*[contains(text(), '#')]")