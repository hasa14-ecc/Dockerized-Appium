import unittest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
import time

capabilities = {
    "platformName": "Android",
    "automationName": "uiautomator2",
    "deviceName": "Android",
    "appPackage": "com.androidapps.unitconverter",
    "appActivity": ".start.StartActivity",
    "noReset": True,
    "newCommandTimeout": 120,
}

appium_server_url = "http://localhost:4723"

class TestUnitConverter(unittest.TestCase):
    def setUp(self):
        self.driver = webdriver.Remote(
            appium_server_url,
            options=UiAutomator2Options().load_capabilities(capabilities)
        )

    def tearDown(self):
        # Do not quit to keep the app open
        pass

    def check_and_skip_popup(self):
        try:
            skip_btn = self.driver.find_element(
                AppiumBy.ID, "com.androidapps.unitconverter:id/btn_skip_all"
            )
            skip_btn.click()
            time.sleep(3)
        except Exception:
            pass  # Button not present

    def test_celcius_to_fahrenheit(self):
        time.sleep(3)  # Wait for app to load

        # Always check for "Skip All" popup
        self.check_and_skip_popup()

        # Click collapse/expand before clicking Temperature
        self.check_and_skip_popup()
        self.driver.find_element(
            AppiumBy.ID, "com.androidapps.unitconverter:id/iv_expanded_indicator"
        ).click()
        time.sleep(0.5)

        # Always check for "Skip All" popup
        self.check_and_skip_popup()
        # Click "Temperature" category
        self.driver.find_element(
            AppiumBy.ID, "com.androidapps.unitconverter:id/rl_category_item"
        ).click()
        time.sleep(1)

        self.check_and_skip_popup()
        # Click "Clear"
        self.driver.find_element(
            AppiumBy.ACCESSIBILITY_ID, "Clear"
        ).click()
        time.sleep(0.5)

        self.check_and_skip_popup()
        # Click number 7
        self.driver.find_element(
            AppiumBy.ID, "com.androidapps.unitconverter:id/rl_seven"
        ).click()
        time.sleep(0.5)

        self.check_and_skip_popup()
        # Click "to" field for result
        self.driver.find_element(
            AppiumBy.ID, "com.androidapps.unitconverter:id/et_to"
        ).click()
        time.sleep(1)

        self.check_and_skip_popup()
        # Extract result from popup
        result = self.driver.find_element(
            AppiumBy.ID, "android:id/message"
        ).text

        print(f"Celcius_to_Farenheit(7) = {result}")

if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
