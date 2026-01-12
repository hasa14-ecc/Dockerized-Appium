import unittest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy

capabilities = dict(
    platformName='Android',
    automationName='uiautomator2',
    deviceName='Android',
    appPackage='com.android.settings',
    appActivity='.Settings'
)

appium_server_url = 'http://localhost:4723'

class TestAppium(unittest.TestCase):
    def setUp(self):
        self.driver = webdriver.Remote(
            appium_server_url,
            options=UiAutomator2Options().load_capabilities(capabilities)
        )

    def tearDown(self):
        if self.driver:
            self.driver.wait_activity(activity='.Settings', interval=5, timeout=10)
            self.driver.quit()

    def test_find_battery(self):
        el = self.driver.find_element(
            by=AppiumBy.XPATH,
            value='//*[@text="Battery"]'
        )
        el.click()

if __name__ == '__main__':
    unittest.main(verbosity=2, warnings='ignore')
