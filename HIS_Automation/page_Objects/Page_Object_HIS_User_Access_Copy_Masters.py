import config
from selenium.webdriver.common.by import By
from selenium.webdriver.ie.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait


class His_Registered_User_Access_Copy:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, config.EXPLICIT_WAIT_SECONDS)
        self.xpath_for_facility_dropdown = "//select[@id='Facility']"
        self.xpath_for_facility_option = "//option[text()='AIG Hospitals, Gachibowli']"
        self.xpath_for_masters_option_in_home_page = "//li[.//div/span[normalize-space(text())='Masters']]"
        self.xpath_for_Masters_pop_up = "//div[@id='popup280']"
        self.xpath_for_yes_button_in_Masters_Pop_up = "//a[@id='btn_yes_desh']"
        self.xpath_for_search_field_in_Masters = "//input[@placeholder='Search']"
        self.xpath_for_User_Access_copy_in_Master = "//li//a[normalize-space(text())='User Access Copy']"
        self.xpath_for_copy_from_option = "//select[@id='ddlcopyfrom']"
        self.xpath_for_save_button = "//a[@id='save']"

    def click_masters(self):
        self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_masters_option_in_home_page)))
        masters_option = self.driver.find_element(By.XPATH, self.xpath_for_masters_option_in_home_page)
        masters_option.click()

    def click_yes_button_in_masters_pop_up(self):
        self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_yes_button_in_Masters_Pop_up)))
        yes_option = self.driver.find_element(By.XPATH, self.xpath_for_yes_button_in_Masters_Pop_up)
        self.driver.execute_script("arguments[0].click();", yes_option)

    def search_option_in_masters(self):
        self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_search_field_in_Masters)))
        search_field_option = self.driver.find_element(By.XPATH, self.xpath_for_search_field_in_Masters)
        search_field_option.send_keys("User Access Copy")

    def click_the_user_access_copy_option(self):
        self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_User_Access_copy_in_Master)))
        user_access = self.driver.find_element(By.XPATH, self.xpath_for_User_Access_copy_in_Master)
        user_access.click()

    def select_option_from_copy_from_drop_down(self):
        self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_copy_from_option)))
        copy_from_option = self.driver.find_element(By.XPATH, self.xpath_for_copy_from_option)

        copy_option = Select(copy_from_option)

        for i in copy_option.options:
            if i.text == "10011612-Kumar":
                i.click()

    def select_options_from_copy_to(self, employees):

        rows = self.driver.find_elements(By.XPATH, "//table[@id='tblcopyto']//tr")

        for row in rows:
            row_text = row.text.strip()

            if row_text in employees:
                row.find_element(By.TAG_NAME, "input").click()

    def click_save_button(self):
        # self.wait.until(expected_conditions.visibility_of_element_located((By.XPATH, self.xpath_for_save_button)))
        save_button = self.driver.find_element(By.XPATH, self.xpath_for_save_button)
        save_button.click()