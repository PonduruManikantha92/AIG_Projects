from Page_Objects.one_aig_page_login import OneAigLoginPage


def do_login(page, executed_list, mobile_number):

    # mobile_number = str(read_excel['Phone_number'].dropna().iloc[1])
    loginPage = OneAigLoginPage(page)
    loginPage.open_login_page(executed_list)
    loginPage.enter_phone_number(executed_list, mobile_number)
    loginPage.click_request_otp_button(executed_list)
    loginPage.enter_otp(executed_list)

    loginPage.click_submit_button(executed_list)
    return loginPage