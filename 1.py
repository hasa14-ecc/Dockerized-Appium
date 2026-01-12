import unittest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

capabilities = {
    "platformName": "Android",
    "automationName": "uiautomator2",
    "deviceName": "Android",
    "appPackage": "com.google.android.calculator",
    "appActivity": "com.android.calculator2.Calculator",
    "language": "en",
    "locale": "US",
    "noReset": True
}

appium_server_url = "http://localhost:4723"


class TestAppium(unittest.TestCase):

    def setUp(self):
        self.driver = webdriver.Remote(
            appium_server_url,
            options=UiAutomator2Options().load_capabilities(capabilities)
        )

    def tearDown(self):
        if self.driver:
            self.driver.quit()

    def test_button_click(self):
        # tugas kamu: klik tombol "7" di Google Calculator
        el = self.driver.find_element(
            by=AppiumBy.ID,
            value="com.google.android.calculator:id/digit_7"
        )
        el.click()


if __name__ == "__main__":
    unittest.main(verbosity=2, warnings="ignore")
