import time

import pytest

from Page_Objects.IP_PRISM import IPPrismPage
from Page_Objects.one_aig_page_login import OneAigLoginPage
from playwright.sync_api import Page, expect


class TestIPPrismPage:

    @pytest.mark.smoke
    def test_ip_prism_page(self, page: Page, executed_list, read_excel, login_page):
        ip_prism_object = IPPrismPage(page)

        ip_prism_object.click_open_the_ip_prism(executed_list)


