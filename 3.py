import unittest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException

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


class TestCalculator(unittest.TestCase):

    def setUp(self):
        self.driver = webdriver.Remote(
            appium_server_url,
            options=UiAutomator2Options().load_capabilities(capabilities)
        )

    def tearDown(self):
        if self.driver:
            self.driver.quit()

    def _find_any_a11y(self, values):
        last_err = None
        for v in values:
            try:
                return self.driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value=v)
            except NoSuchElementException as e:
                last_err = e
        raise last_err

    def test_sum(self):
        plus_vals = ["plus", "Plus", "+", "Add", "addition", "Addition"]
        eq_vals = ["equals", "Equals", "=", "Equal"]

        for i in range(9):
            for j in range(9):
                self.driver.find_element(
                    by=AppiumBy.ACCESSIBILITY_ID,
                    value=str(i)
                ).click()

                self._find_any_a11y(plus_vals).click()

                self.driver.find_element(
                    by=AppiumBy.ACCESSIBILITY_ID,
                    value=str(j)
                ).click()

                self._find_any_a11y(eq_vals).click()

                expected_result = str(i + j)

                self.driver.implicitly_wait(2)

                actual_result = self.driver.find_element(
                    by=AppiumBy.ID,
                    value="com.google.android.calculator:id/result_final"
                )

                self.assertIn(expected_result, actual_result.text)


if __name__ == "__main__":
    unittest.main(verbosity=2, warnings="ignore")
