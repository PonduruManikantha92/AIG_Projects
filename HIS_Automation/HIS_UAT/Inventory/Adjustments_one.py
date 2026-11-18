import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import config
import pandas as pd
import time
import pandas as pd
from selenium import webdriver
from selenium.common import TimeoutException
from selenium.webdriver import Keys
from selenium.webdriver.common import keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait

class Adjustments_one:
    def __init__(self):
        self.driver = None
    def read_an_excel_file(self):
        file_path = str(config.INVENTORY_TEST_DATA_PATH)

        excel = pd.ExcelFile(file_path)

        login_df = excel.parse("LoginPage")
        inventory_df = excel.parse("Inventory")
        adjustments_df = excel.parse("Adjustments")

        # Login
        url = config.HIS_URL
        username = config.HIS_USERNAME
        password = config.HIS_PASSWORD

        # Inventory
        facility_option = inventory_df['Inputs'].iloc[0]
        main_menu_option = inventory_df['Inputs'].iloc[1]
        drop_down_option = inventory_df['Inputs'].iloc[2]
        footer_option = inventory_df['Inputs'].iloc[3]
        search_field_option = inventory_df['Inputs'].iloc[4]

        # Adjustments
        adjustment_type = adjustments_df['Inputs'].iloc[0]
        search_option_list = adjustments_df['Search_Options'].dropna().tolist()
        batch_number_list = adjustments_df['Batch'].dropna().tolist()
        quantity_number_list = adjustments_df['Quantity'].dropna().tolist()

        return (
            url,
            username,
            password,
            main_menu_option,
            drop_down_option,
            footer_option,
            search_field_option,
            facility_option,
            adjustment_type,
            search_option_list,
            batch_number_list,
            quantity_number_list
        )
    def login_page(self, url, username, password, facility_option):
        self.driver = webdriver.Chrome()

        ############### Credentials ###############################
        self.url = url
        self.username = username
        self.password = password
        self.facility = facility_option
        self.driver.get(self.url)
        self.driver.maximize_window()
        self.driver.implicitly_wait(config.IMPLICIT_WAIT_SECONDS)

        ############### login page xpaths ###############################
        xpath_for_his_LoginPage_UserName = "//input[@id='txtLoginName']"
        xpath_for_his_LoginPage_Password = "//input[@id='txtPassword']"
        xpath_for_his_LoginPage_SubmitButton = "//input[@value='Login']"
        xpath_for_pop_up = "(//div[@id='popup650'])[2]"
        xpath_for_yes_button_in_active_session_pop_up = "//a[@id='btnYesAlreadyLogedinPopup']"
        xpath_for_facility_option = "//select[@id='Facility']"


        ############### Initializing wait ###############################
        wait = WebDriverWait(self.driver, config.EXPLICIT_WAIT_SECONDS)
        ############### Waiting and entering the username ###############################
        user_name = self.driver.find_element(By.XPATH, xpath_for_his_LoginPage_UserName)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_his_LoginPage_UserName)))
        user_name.send_keys(self.username)

        ############### Waiting and entering the password ###############################
        pass_word = self.driver.find_element(By.XPATH, xpath_for_his_LoginPage_Password)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_his_LoginPage_Password)))
        pass_word.send_keys(self.password)

        ############### Waiting and clicking the submit button ###############################
        submit_button = self.driver.find_element(By.XPATH, xpath_for_his_LoginPage_SubmitButton)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_his_LoginPage_SubmitButton)))
        submit_button.click()

        ############### Waiting and clicking the Yes button in Pop up ###############################
        yes_button = self.driver.find_element(By.XPATH, xpath_for_yes_button_in_active_session_pop_up)
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_pop_up)))
        yes_button.click()

        ############### Waiting and clicking the facility dropdown ###############################
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_facility_option)))
        f_option = self.driver.find_element(By.XPATH, xpath_for_facility_option)
        facility = Select(f_option)
        for option in facility.options:
            if option.text.strip() == self.facility:
                option.click()

        time.sleep(5)

    def adjustments_func(self, main_menu_option, drop_down_option, footer_option, search_field_option, adjustment_type,
                         search_option_list, batch_number_list, quantity_number_list):

        adjustment_items = list(search_option_list)
        batch_numbers = list(batch_number_list)
        quantities = list(quantity_number_list)
        self.main_menu_option = main_menu_option
        self.drop_down_option = drop_down_option
        self.footer_option = footer_option
        self.search_field_option = search_field_option
        # self.adjustment_type = adjustment_type
        self.search_options = search_option_list
        # self.batch_number = batch_number_list
        # self.quantity_numbers = quantity_number_list
        ############### Adjustment page page xpaths ###############################
        xpath_for_all_the_options_in_His = "//section//ul[@id='da-thumbs']//li"
        xpath_for_inventory_dropdown = "//div[@id='popup280']"
        xpath_for_dropdown_values_of_inventory_pop_up = "//select[@id='Department']"
        xpath_for_footer_in_inventory_pop_up = "//div[@id='popup280']//footer//a"
        xpath_for_search_field_in_inventory = "//input[@id='nav-search']"
        # xpath_for_Indent_Items = f"//li//ul//li//a[normalize-space()='{self.search_field_option}']"
        xpath_for_adjustment_type = "//select[@id='ddlAdjust']"
        xpath_for_tick_mark = "//i[@id='fafatick']"
        xpath_for_search_option_in_adjustment = "//input[@id='search']"
        xpath_for_options_under_the_adjustment_items = "//table[@id='Adjustmnttabl']//tbody//tr"

        if not adjustment_items or not batch_numbers or not quantities:
            raise ValueError("Adjustment test data is empty")
        wait = WebDriverWait(self.driver, config.EXPLICIT_WAIT_SECONDS)

        ############### Wait and select option from the Main page ###############################
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_all_the_options_in_His)))
        all_options = self.driver.find_elements(By.XPATH, xpath_for_all_the_options_in_His)
        for option in all_options:
            if option.text.strip() == self.main_menu_option:
                option.click()
                break

        ############### Wait and select option from the inventory dropdown ###############################
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_inventory_dropdown)))
        inventory_dropdown_values = self.driver.find_element(By.XPATH,
                                                             xpath_for_dropdown_values_of_inventory_pop_up)
        dropdown_values = Select(inventory_dropdown_values)
        for options in dropdown_values.options:
            if options.text.strip() == self.drop_down_option:
                options.click()
                break

        ############### wait and select "Yes" or "No" from the Inventory Pop up ###############################
        wait.until(
            expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_footer_in_inventory_pop_up)))
        footer_locator_in_inventory_pop_up = self.driver.find_elements(By.XPATH,
                                                                       xpath_for_footer_in_inventory_pop_up)
        for button in footer_locator_in_inventory_pop_up:
            if button.text.strip() == self.footer_option:
                button.click()
                break
            elif button.text.strip() == self.footer_option:
                button.click()
                break
            else:
                print("No options found in footer")
                break

        ############### wait and enter option into the search field ###############################
        # wait.until(
        #     expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_search_field_in_inventory)))
        # search_field = self.driver.find_element(By.XPATH, xpath_for_search_field_in_inventory)
        # search_field.send_keys(self.search_field_option)

        xpath_for_Item_store_mapping = "(//ul[@class='mainList']//li)[19]"
        wait.until(
            expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_Item_store_mapping)))
        item_Store = self.driver.find_element(By.XPATH, xpath_for_Item_store_mapping)
        item_Store.click()

        time.sleep(2)

        xpath_for_adjustments = "//ul[contains(@class,'sidebar-third-level')]//a[normalize-space()='Adjustments']"

        wait = WebDriverWait(self.driver, 20)

        # Wait for element presence
        adjustment_element = wait.until(
            expected_conditions.presence_of_element_located((By.XPATH, xpath_for_adjustments)))
        # Scroll into view using JavaScript
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", adjustment_element)
        # Click using JavaScript (safer for custom menus)
        self.driver.execute_script("arguments[0].click();", adjustment_element)

        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_adjustment_type)))
        adjustment = self.driver.find_element(By.XPATH, xpath_for_adjustment_type)
        adjustment_type = Select(adjustment)
        for option in adjustment_type.options:
            if option.text.strip() == "Adjustment Issue":
                option.click()

        ############### wait and click the Tick mark ###############################
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_tick_mark)))
        Tick_mark = self.driver.find_element(By.XPATH, xpath_for_tick_mark)
        Tick_mark.click()

        # Example: iterate safely
        for index,(search_item, batch, qty) in enumerate(zip(adjustment_items, batch_numbers, quantities), start=1):

            print(search_item, batch, qty)
            # perform adjustment automation here

            xpath_for_search_field = "//input[@id='search']"
            wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_search_field)))
            search_field = self.driver.find_element(By.XPATH, xpath_for_search_field)
            search_field.send_keys(f"{search_item}")

            xpath_for_result = f"(//td[normalize-space()='{search_item}'])[1]"
            wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_result)))
            resultant = self.driver.find_element(By.XPATH, xpath_for_result)
            resultant.click()
            time.sleep(2)
            xpath_for_serial_no = f"//td[@ctype='SlNo' and normalize-space()='{index}']"
            wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_serial_no)))
            serial_number = self.driver.find_element(By.XPATH, xpath_for_serial_no)
            serial_number.click()

            xpath_for_delete_pop_up = "//div[@id='DltRowFromGrid']"
            xpath_for_yes_button_in_delete_pop_up = "//a[@id='BtnDltYes']"
            wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_delete_pop_up)))
            yes_button = self.driver.find_element(By.XPATH, xpath_for_yes_button_in_delete_pop_up)
            yes_button.click()

            batch_str = str(batch).strip()
            xpath_for_Batch_number = (
                f"//table[@id='tbldrugdtaillist']//td[@ctype='Batchno' "
                f"and (normalize-space()='{batch_str}' "
                f"or normalize-space()='0{batch_str}')]"
            )

            wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_Batch_number)))
            batch_number_fields = self.driver.find_element(By.XPATH, xpath_for_Batch_number)
            batch_number_fields.click()

            xpath_for_item_expired_pop_up = "//div[@id='checkalert']//div[contains(@class, 'modal')]"
            xpath_for_yes_button_in_item_expired_pop_up = "//footer[@class='popupHeader']//a[@id='btnYes1']"

            try:

                popup_wait = WebDriverWait(self.driver, 5)
                # Wait for popup to be visible
                popup_wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_item_expired_pop_up)))
                # Wait for YES button to be present
                yes_button = popup_wait.until(expected_conditions.presence_of_element_located((By.XPATH, xpath_for_yes_button_in_item_expired_pop_up)))
                # Scroll into view
                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", yes_button)

                # JS click (most reliable for popups)
                self.driver.execute_script("arguments[0].click();", yes_button)

                print("Expired item popup → YES clicked")

            except TimeoutException:
                # Popup did NOT appear → normal flow
                print("No expired popup → continuing normally")

            batch_stri = str(batch).zfill(8)

            xpath_for_quantity_in_Table_Three = (
                f"//table[@id='tbldrugitemdesc']//tr["
                f"td[@ctype='Batchno' and normalize-space()='{batch_stri}']"
                f"]//td[@ctype='qty']//input"
            )

            # 1️⃣ Wait only for presence (NOT visibility)
            quant_field = wait.until(expected_conditions.presence_of_element_located((By.XPATH, xpath_for_quantity_in_Table_Three)))

            # 2️⃣ Scroll into view
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", quant_field)

            # 3️⃣ Ensure field is enabled
            wait.until(lambda d: quant_field.is_enabled())

            # 4️⃣ Clear & enter quantity
            # quant_field.clear()
            quant_field.send_keys(str(qty))

            search_field.clear()

            time.sleep(5)

        xpath_for_reason_dropdown = "//select[@id='CmbRemark']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_reason_dropdown)))
        dropdown = self.driver.find_element(By.XPATH, xpath_for_reason_dropdown)
        drop_down_opt = Select(dropdown)
        for option in drop_down_opt.options:
            if option.text.strip() == "Other":
                option.click()

        xpath_for_save_button = "//a[@id='save']"
        wait.until(expected_conditions.visibility_of_element_located((By.XPATH, xpath_for_save_button)))
        save_button = self.driver.find_element(By.XPATH, xpath_for_save_button)
        save_button.click()

adjustments_inventory = Adjustments_one()
url, username, password, main_menu_option, drop_down_option, footer_option, search_field_option, facility_option, adjustment_type, search_option_list, batch_number_list, quantity_number_list   = adjustments_inventory.read_an_excel_file()
adjustments_inventory.login_page(url, username, password, facility_option)
adjustments_inventory.adjustments_func(main_menu_option, drop_down_option, footer_option, search_field_option, adjustment_type,search_option_list, batch_number_list, quantity_number_list)