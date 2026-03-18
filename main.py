import os
import time
from scraper import ShopeeScraperAgent
from agent import analyze_and_summarize_voucher, ask_user_to_save

def main():
    print("=============================================")
    print("      HỆ THỐNG AGENT SĂN SALE TỰ ĐỘNG      ")
    print("          Mô phỏng tích hợp đa sàn           ")
    print("=============================================")
    print("\nKhởi tạo các đặc vụ Crawler (Web Scraping / API)...")
    
    # 1. Khởi tạo Scraper Agent (Sử dụng API hoặc Session trên Web)
    # crawler = ShopeeScraperAgent(cookies=my_cookies)
    
    print("\nĐang quét liên tục trên (Shopee, Lazada, Tiktok) để tìm Voucher...")
    time.sleep(2) # Mô phỏng thời gian chờ săn sale

    # 2. Scrape/Call API lấy mã
    # raw_vouchers = crawler.hunt_vouchers("https://shopee.vn/m/ma-giam-gia")
    
    # Ở đây chúng ta mô phỏng một voucher mà Agent vừa lấy được dưới dạng text thô:
    raw_vouchers = [
        "150K Đơn 400K Thời Trang Mỹ Phẩm HSD: ngày mai, thanh toán SPay",
        "Mã Freeship 15k Đơn 0đ Tất Cả Sản phẩm",
    ]
    print(f"Bắt được {len(raw_vouchers)} mã!")

    # 3. Chuyển thông tin cho LLM Agent Xử lý, Tóm tắt và Hỏi ý kiến người dùng
    for raw in raw_vouchers:
        print(f"\n[XỬ LÝ MÃ] Agent đang phân tích nội dung text: '{raw}'")
        
        # Gọi Agent (yêu cầu GOOGLE_API_KEY)
        if os.environ.get("GOOGLE_API_KEY"):
            summary_and_suggestion = analyze_and_summarize_voucher(raw)
            ask_user_to_save(summary_and_suggestion)
        else:
            print("⚠️ (Bạn chưa cài đặt biến môi trường GOOGLE_API_KEY. Dưới đây là demo nội dung Agent sẽ tạo ra):")
            print("""
            🌟 **QUYỀN LỢI**: Giảm 150K
            💰 **ĐIỀU KIỆN**: Đơn tối thiểu 400K, ngành Hàng Thời Trang, Mỹ Phẩm, Thanh toán ShopeePay
            ⏰ **HẠN DÙNG**: Ngày mai
            💡 **ĐÁNH GIÁ CỦA AGENT**: Đây là một mã RẤT XỊN (Giảm giá ~37% đơn hàng). Bạn nên lưu lại ngay kẻo lỡ.
            
            Bạn có muốn tôi lưu mã này vào Kho Voucher và áp dụng ngay bây giờ không? (Y/N)
            """)
            
            res = input("Bạn: ")
            if res.lower() in ['y', 'yes', 'có', 'co']:
                print("✅ Agent đã lưu vào ví Voucher của bạn trên App.")
            else:
                print("❌ Đã bỏ qua.")
            
        time.sleep(1)
        
    print("\nAgent đã hoàn thành ca làm việc. Đang tiếp tục theo dõi background...")

if __name__ == "__main__":
    main()
