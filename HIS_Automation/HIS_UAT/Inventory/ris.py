import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class phone_number_editing:
    def phone_no_editing(self):
        driver = webdriver.Chrome()
        driver.get(config.RIS_URL)
        driver.maximize_window()
        xpath_for_user_name = "(//input[@type='text'])[1]"
        xpath_for_password = "(//input[@type='text'])[2]"
        xpath_for_login_button = "//button[@value='LOGIN']"
        wait = WebDriverWait(driver, config.EXPLICIT_WAIT_SECONDS)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_user_name)))
        user_name = driver.find_element(By.XPATH, xpath_for_user_name)
        user_name.send_keys(config.RIS_USERNAME)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_password)))
        pass_word = driver.find_element(By.XPATH, xpath_for_password)
        pass_word.send_keys(config.RIS_PASSWORD)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_login_button)))
        login_button = driver.find_element(By.XPATH, xpath_for_login_button)
        login_button.click()

        xpath_for_security_button = "//i[@class='img-sidemenu ki ki-security-user-fill ng-star-inserted']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_security_button)))
        security = driver.find_element(By.XPATH, xpath_for_security_button)
        security.click()

        xpath_for_user_creation = "//span[normalize-space()='User Creation']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_user_creation)))
        user_creation = driver.find_element(By.XPATH, xpath_for_user_creation)
        user_creation.click()

        xpath_for_advance_search = "//i[@title='Advance Search']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_advance_search)))
        advance_search = driver.find_element(By.XPATH, xpath_for_advance_search)
        advance_search .click()
        time.sleep(3)
        xpath_for_include_doc_check_box= "//input[@id='chkincludeDoctor']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_include_doc_check_box)))
        include_doc_check_box = driver.find_element(By.XPATH, xpath_for_include_doc_check_box)
        include_doc_check_box.click()
        time.sleep(3)
        xpath_for_input_box_of_advance_search = "//input[@placeholder='Enter Name']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_input_box_of_advance_search)))
        input_box_under_advance_search = driver.find_element(By.XPATH, xpath_for_input_box_of_advance_search)
        input_box_under_advance_search.send_keys(config.RIS_SEARCH_ID)
        time.sleep(3)
        xpath_for_search_button = "//i[@class='fa fa-search']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_search_button)))
        advance_search_button = driver.find_element(By.XPATH, xpath_for_search_button)
        advance_search_button.click()

        xpath_for_edit_button = "//i[@class='fa fa-pencil pull-right mt-1']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_edit_button)))
        edit_button = driver.find_element(By.XPATH, xpath_for_edit_button)
        edit_button.click()

        xpath_for_contact_information = "//body/app-dashboard/div[@class='ng-star-inserted']/div[contains(@class,'app-body')]/main[@class='main']/div[contains(@class,'container-fluid')]/app-usercreation[@class='ng-star-inserted']/div[@class='page-container bbg-enable page-scroll']/form[@id='style-1']/div[@class='row m-0']/div[@class='col-md-9 pr-0']/div[@class='form-group']/accordion[@role='tablist']/accordion-group[2]/div[1]/div[1]/div[1]/div[1]/div[1]"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_contact_information)))
        contact_information = driver.find_element(By.XPATH, xpath_for_contact_information)
        contact_information.click()

        xpath_for_contact_number = "//input[@name='PhoneNo']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_contact_number)))
        phone_number = driver.find_element(By.XPATH, xpath_for_contact_number)
        phone_number.send_keys(config.RIS_TEST_PHONE)

        # xpath_for_contact_number_sms = "//input[@name='PhoneNoSms']"
        # wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_contact_number_sms)))
        # phone_number_sms = driver.find_element(By.XPATH, xpath_for_contact_number_sms)
        # phone_number_sms.send_keys("8328053255")

        xpath_for_update_button = "//button[@value='Update']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_update_button)))
        update_button = driver.find_element(By.XPATH, xpath_for_update_button)
        update_button.click()




        time.sleep(20)

testing = phone_number_editing()
testing.phone_no_editing()