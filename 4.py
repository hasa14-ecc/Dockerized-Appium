import unittest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

capabilities = dict(
    platformName="Android",
    automationName="uiautomator2",
    deviceName="emulator-5554",
    appPackage="com.google.android.calculator",
    appActivity="com.android.calculator2.Calculator",
    language="en",
    locale="US",
    noReset=True,
    # optional biar lebih stabil
    newCommandTimeout=120,
)

appium_server_url = "http://127.0.0.1:4723"

PKG = "com.google.android.calculator"
ID = lambda x: f"{PKG}:id/{x}"


class TestCalculatorTrigonometry(unittest.TestCase):
    def setUp(self):
        self.driver = webdriver.Remote(
            appium_server_url,
            options=UiAutomator2Options().load_capabilities(capabilities),
        )
        self.wait = WebDriverWait(self.driver, 20)

    def tearDown(self):
        if self.driver:
            self.driver.quit()

    # ---------- helpers ----------
    def click_if_exists(self, by, value, timeout=2):
        try:
            el = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((by, value))
            )
            el.click()
            return True
        except Exception:
            return False

    def wait_click(self, by, value, timeout=20):
        el = WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )
        el.click()
        return el

    def tap_digit(self, d: str):
        # try by id first
        if self.click_if_exists(AppiumBy.ID, ID(f"digit_{d}"), timeout=2):
            return
        # fallback: try accessibility id (content-desc) = digit
        if self.click_if_exists(AppiumBy.ACCESSIBILITY_ID, str(d), timeout=2):
            return
        # fallback: try by text
        self.wait_click(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().className("android.widget.Button").text("{d}")',
            timeout=5,
        )

    def press_clear(self):
        # id variants
        for rid in ("clr", "del", "clear"):
            if self.click_if_exists(AppiumBy.ID, ID(rid), timeout=2):
                return
        # accessibility variants
        for desc in ("clear", "Clear", "delete", "Delete", "del", "DEL"):
            if self.click_if_exists(AppiumBy.ACCESSIBILITY_ID, desc, timeout=2):
                return
        # fallback contains
        self.wait_click(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("clear")',
            timeout=5,
        )

    def press_equals(self):
        # id variants
        for rid in ("eq", "equals"):
            if self.click_if_exists(AppiumBy.ID, ID(rid), timeout=2):
                return
        # accessibility variants (di emu kamu kemungkinan "equals")
        for desc in ("equals", "Equals", "=", "equal", "Equal"):
            if self.click_if_exists(AppiumBy.ACCESSIBILITY_ID, desc, timeout=2):
                return
        # fallback contains
        self.wait_click(
            AppiumBy.ANDROID_UIAUTOMATOR,
            'new UiSelector().descriptionContains("equals")',
            timeout=5,
        )

    def open_scientific_panel(self):
        """
        Pastikan tombol sin/cos/tan muncul.
        Biasanya:
        - rotate landscape, atau
        - swipe keypad, atau
        - ada tombol expand.
        Kita coba semua yang ringan dulu.
        """
        # 1) Coba klik tombol expand/more jika ada
        for desc in ("expand", "Expand", "more options", "More options", "More", "more"):
            self.click_if_exists(AppiumBy.ACCESSIBILITY_ID, desc, timeout=1)

        self.click_if_exists(
            AppiumBy.XPATH,
            "//android.widget.ImageButton[contains(@content-desc,'Expand') or "
            "contains(@content-desc,'More') or contains(@content-desc,'more')]",
            timeout=1,
        )

        if self.is_trig_ready():
            return

        # 2) Coba swipe ke kiri (scientific page)
        try:
            size = self.driver.get_window_size()
            y = int(size["height"] * 0.75)
            x1 = int(size["width"] * 0.85)
            x2 = int(size["width"] * 0.15)
            self.driver.swipe(x1, y, x2, y, 400)
        except Exception:
            pass

        if self.is_trig_ready():
            return

        # 3) Terakhir: rotate landscape (paling sering munculin scientific)
        try:
            self.driver.orientation = "LANDSCAPE"
        except Exception:
            pass

        if self.is_trig_ready():
            return

        raise TimeoutException(
            "Scientific trig buttons not found. Tombol sin/cos/tan tidak muncul setelah expand/swipe/rotate."
        )

    def is_trig_ready(self):
        # prefer ID kalau tersedia
        for rid in ("fun_sin", "sin"):
            try:
                WebDriverWait(self.driver, 2).until(
                    EC.presence_of_element_located((AppiumBy.ID, ID(rid)))
                )
                return True
            except Exception:
                pass

        # fallback by accessibility/text
        try:
            WebDriverWait(self.driver, 1).until(
                EC.presence_of_element_located(
                    (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().textContains("sin")')
                )
            )
            return True
        except Exception:
            return False

    def press_trig(self, trig_func: str):
        # trig_func: "sin"/"cos"/"tan"
        id_map = {"sin": "fun_sin", "cos": "fun_cos", "tan": "fun_tan"}
        rid = id_map[trig_func]

        if self.click_if_exists(AppiumBy.ID, ID(rid), timeout=2):
            return

        # fallback: accessibility id (kadang "sine"/"cosine"/"tangent")
        a11y_map = {
            "sin": ["sin", "sine", "Sin", "Sine"],
            "cos": ["cos", "cosine", "Cos", "Cosine"],
            "tan": ["tan", "tangent", "Tan", "Tangent"],
        }
        for v in a11y_map[trig_func]:
            if self.click_if_exists(AppiumBy.ACCESSIBILITY_ID, v, timeout=1):
                return

        # fallback: text
        self.wait_click(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiSelector().text("{trig_func}")',
            timeout=5,
        )

    def get_result(self) -> str:
        # Google Calc: result_final
        el = self.wait.until(
            EC.presence_of_element_located((AppiumBy.ID, ID("result_final")))
        )
        return el.text.strip().replace("−", "-")

    # ---------- test ----------
    def test_sin_cos_tan(self):
        self.open_scientific_panel()

        test_cases = [
            ("sin", "90", "1"),
            ("sin", "0", "0"),
            ("sin", "30", "0.5"),
            ("cos", "0", "1"),
            ("cos", "90", "0"),
            ("cos", "60", "0.5"),
            ("tan", "0", "0"),
            ("tan", "45", "1"),
        ]

        for trig_func, angle, expected in test_cases:
            with self.subTest(trig=trig_func, angle=angle):
                self.press_clear()
                self.press_trig(trig_func)

                for digit in angle:
                    self.tap_digit(digit)

                self.press_equals()
                actual = self.get_result()

                try:
                    exp_f = float(expected)
                    act_f = float(actual)
                    self.assertAlmostEqual(
                        act_f, exp_f, places=5,
                        msg=f"{trig_func}({angle}) = {actual} (expected {expected})"
                    )
                except ValueError:
                    self.assertEqual(
                        actual, expected,
                        msg=f"{trig_func}({angle}) = {actual} (expected {expected})"
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2, warnings="ignore")
