import config
import time

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from Utilities.customLogger import LogGen
from page_Objects.Page_Object_HIS_User_Access_Copy_Masters import His_Registered_User_Access_Copy
from page_Objects.Page_Object_HIS_User_Creation_Masters import His_User_Registration
from page_Objects.Page_Objects_HIS_Login_Page import His_Login_Page
from page_Objects.Page_Objects_HIS_Front_Office_Registration import His_OutPatient_Registration
from testCases.test_login_page_HIS import TestHIS_Login_Page


class TestUserCreation(TestHIS_Login_Page):

    @pytest.mark.smoke
    def test_his_user_creation(self, pandas_excel, test_his_login_page):
        ###################### Reading a sheet called Masters abd a column called Mastersoptions from excelwork book ###############################
        data = pandas_excel('Masters')
        self.logger.info("*********Reading a sheet called Masters from excelwork book*************")
        search_option_name = data['MasterOptions'].dropna().iloc[0]
        self.logger.info(f'{search_option_name}')

        driver = test_his_login_page
        ###################### Assigning an oject to the Paje Object class name ###############################
        user_register_object = His_User_Registration(driver)
        self.logger.info(f'{user_register_object}')


        ###################### Selecting a Facility ###############################
        user_register_object.select_facility(driver)

        wait  = WebDriverWait(driver, config.EXPLICIT_WAIT_SECONDS)
        ###################### waiting and clicking the Masters option in Home Page ###############################
        wait.until(expected_conditions.visibility_of_element_located(
            (By.XPATH, user_register_object.xpath_for_masters_option_in_home_page)))
        user_register_object.click_masters()

        ###################### waiting and clicking the yes button in the Masters Pop Up ###############################
        wait.until(expected_conditions.visibility_of_element_located(
            (By.XPATH, user_register_object.xpath_for_yes_button_in_Masters_Pop_up)))
        user_register_object.click_yes_button_in_masters_pop_up()

        ###################### waiting and clicking the search option ###############################
        wait.until(expected_conditions.visibility_of_element_located(
            (By.XPATH, user_register_object.xpath_for_search_field_in_Masters)))
        user_register_object.search_option_in_masters(search_option_name)

        ###################### waiting and clicking the user access option ###############################
        wait.until(expected_conditions.visibility_of_element_located(
            (By.XPATH, user_register_object.xpath_for_User_Access_under_User_Access_in_Master)))
        user_register_object.click_the_user_access_option()

        ###################### Iterating through all the columns and assigning the columns #############################
        for index, row in data.iterrows():
            Name = row['Name']
            LoginName = row['LoginName']
            Password = row['Password']
            Confirm_Password = row['Confirm_Password']
            Interface_ID = row['Interface_ID']
            Department = row['Department']
            Mobile_Number = row['Mobile_Number']

            ###################### Waiting and entering the Name ###########################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_Name_in_user_access)))
            user_register_object.enter_name_in_user_access(Name)

            ###################### Waiting and entering the Login Name #######################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_Login_name_in_user_access)))
            user_register_object.enter_login_name_in_user_access(LoginName)

            ###################### Waiting and entering the Password ##########################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_Password_in_user_access)))
            user_register_object.enter_password_in_user_access(Password)

            ###################### Waiting and entering the confirm Password ####################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_Confirm_Password_in_user_access)))
            user_register_object.enter_confirm_password_in_user_access(Confirm_Password)

            ###################### Waiting and entering the interface id ########################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_Interface_ID_in_user_access)))
            user_register_object.enter_interface_id(Interface_ID)

            ###################### Waiting and entering the departments name ####################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_department_names_in_user_access)))
            user_register_object.enter_department_names(Department)

            ###################### Waiting and entering the Login Name #########################
            wait.until(expected_conditions.visibility_of_element_located(
                 (By.XPATH, user_register_object.xpath_for_mobile_number_in_user_access)))
            user_register_object.enter_mobile_number(Mobile_Number)

            ###################### Waiting and entering the Login Name ####################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_save_button_in_user_access)))
            user_register_object.click_save_button()

            ###################### Waiting and clicking the yes button in the save pop up ####################
            wait.until(expected_conditions.visibility_of_element_located(
                (By.XPATH, user_register_object.xpath_for_save_confirmation_pop_up_in_user_access)))
            user_register_object.click_yes_button_in_save_pop_up()
            time.sleep(1)

        wait.until(expected_conditions.visibility_of_element_located(
            (By.XPATH, user_register_object.xpath_for_home_button)))
        user_register_object.click_the_home_page_button()



    @pytest.mark.smoke
    def test_choose_user_access_copy(self,  pandas_excel, test_his_login_page):
        data = pandas_excel('Masters')
        employees = set(data["Name"].astype(str) + "-" + data["LoginName"].astype(str))

        driver = test_his_login_page
        user_access_copy = His_Registered_User_Access_Copy(driver)
        user_access_copy.click_masters()

        user_access_copy.click_yes_button_in_masters_pop_up()

        user_access_copy.search_option_in_masters()

        user_access_copy.click_the_user_access_copy_option()

        user_access_copy.select_option_from_copy_from_drop_down()

        user_access_copy.select_options_from_copy_to(employees)

        user_access_copy.click_save_button()
        time.sleep(20)

    # def i_nutrimon_login(self):

