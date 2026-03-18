"""
Ví dụ về việc tích hợp mã Crawler / Auto-buy có sẵn từ các repo Github.
(Tham khảo: github.com/rafinetiz/shopee hoặc github repositories về "Shopee auto collect voucher")

QUAN TRỌNG: Các sàn thương mại điện tử (Shopee, Lazada, Tiktok) thường có hệ thống
chống bot (Akamai, Cloudflare) rất mạnh mẽ. Sử dụng undetected-chromedriver là một cách
để bypass 1 phần, nhưng rủi ro khóa tài khoản (Ban Account) là rất cao.
"""

import time
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ShopeeScraperAgent:
    def __init__(self, cookies=None):
        options = uc.ChromeOptions()
        # Chạy ẩn (headless) trong các môi trường server
        # options.add_argument('--headless')
        options.add_argument('--disable-popup-blocking')
        self.driver = uc.Chrome(options=options)
        self.cookies = cookies

    def login_with_cookies(self):
        print("🌐 Đang truy cập Shopee...")
        self.driver.get('https://shopee.vn/')
        time.sleep(2)
        
        if self.cookies:
            for cookie in self.cookies:
                self.driver.add_cookie(cookie)
            self.driver.refresh()
            print("🔑 Đã đăng nhập bằng cookies.")
            time.sleep(3)

    def hunt_vouchers(self, url):
        print(f"🚀 Bắt đầu săn mã tại trang: {url}")
        self.driver.get(url)
        time.sleep(3) # Wait for page load
        
        vouchers = []
        try:
            # Ví dụ: Tìm các nút "Lưu" hoặc đoạn text voucher trên màn hình
            # XPath này chỉ là ví dụ (giả định), vì giao diện Shopee thay đổi liên tục
            voucher_elements = WebDriverWait(self.driver, 5).until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@class, 'voucher-ticket')]"))
            )
            
            for el in voucher_elements:
                raw_text = el.text
                print(f"Bắt được mã: {raw_text[:30]}...")
                vouchers.append(raw_text)
                
                # Logic click vào nút "Lưu" (Save button)
                # save_btn = el.find_element(By.XPATH, ".//button[text()='Lưu']")
                # save_btn.click()
                
            return vouchers
        except Exception as e:
            print("Không tìm thấy voucher nào hoặc chặn Captcha.")
            return []

    def close(self):
        self.driver.quit()

# ------- Example -------
if __name__ == "__main__":
    print("Khởi động môi trường Scraper...")
    # crawler = ShopeeScraperAgent()
    # crawler.login_with_cookies()
    # found_vouchers = crawler.hunt_vouchers("https://shopee.vn/m/ma-giam-gia")
    # crawler.close()
