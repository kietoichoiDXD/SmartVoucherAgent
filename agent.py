import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate

# You must set GOOGLE_API_KEY in your environment variables
llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0.2)

PROMPT_TEMPLATE = """
Bạn là một trợ lý ảo săn mã giảm giá (Voucher Agent) thông minh.
Dưới đây là thông tin chi tiết về một mã giảm giá vừa săn được từ một sàn thương mại điện tử (Shopee, Lazada, Tiktok,...):

RAW VOUCHER TEXT:
{raw_voucher_text}

Nhiệm vụ của bạn là:
1. Tóm tắt ngắn gọn quyền lợi của mã này (Giảm bao nhiêu, tối đa bao nhiêu).
2. Quy định và điều kiện sử dụng (Đơn tối thiểu, áp dụng cho ngành hàng nào, loại thanh toán nào).
3. Hạn sử dụng (Thời gian bắt đầu, kết thúc).
4. Gợi ý đánh giá xem mã này có "Xịn" không (dựa trên giá trị giảm giá/tỉ lệ % giảm) và người dùng có nên dùng không.
5. Cuối cùng, hãy hỏi người dùng xem: "Bạn có muốn tôi lưu mã này vào Kho Voucher và áp dụng ngay bây giờ không?" bằng tiếng Việt một cách tự nhiên.

Vui lòng định dạng đẹp, dễ hiểu.
"""

def analyze_and_summarize_voucher(raw_voucher_text: str):
    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    chain = prompt | llm
    
    print("\n⏳ Agent đang phân tích mã giảm giá...")
    response = chain.invoke({"raw_voucher_text": raw_voucher_text})
    
    return response.content

def ask_user_to_save(voucher_details: str):
    print("\n================ VOUCHER TÌM THẤY ================\n")
    print(voucher_details)
    print("\n==================================================")
    
    user_input = input("Trình quản lý Agent: Trả lời 'Có' hoặc 'Không' (Y/N): ")
    if user_input.lower() in ['y', 'yes', 'có']:
        print("✅ Đã lưu voucher vào kho và sẵn sàng sử dụng!")
        # Thực hiện logic gọi API để lưu vào CSDL hoặc Account của người dùng tại đây
        return True
    else:
        print("❌ Đã bỏ qua voucher này.")
        return False

# ----- Test nhanh -----
if __name__ == "__main__":
    # Test text copied from Shopee
    sample_raw_shopee_voucher = "Giảm 15% Tối đa ₫100k Đơn Tối Thiểu ₫400k HSD: 12.12.2023 - 15.12.2023 Áp dụng cho Thời trang Nam Thanh toán qua ShopeePay Quà tặng từ shop"
    
    # In reality, you'd need the API key to run this locally
    if os.environ.get("GOOGLE_API_KEY"):
        analysis = analyze_and_summarize_voucher(sample_raw_shopee_voucher)
        ask_user_to_save(analysis)
    else:
        print("Vui lòng thiết lập biến môi trường GOOGLE_API_KEY để chạy thử nghiệm.")
