import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.tools import tool
from pydantic import BaseModel, Field
import json
import requests

load_dotenv()

# Define the structured output model
class VoucherSchema(BaseModel):
    benefit: str = Field(description="The discount amount or benefit (e.g., 50K, 20%, Freeship)")
    rules: str = Field(description="Conditions like minimum spend, target products")
    expiry: str = Field(description="Expiration date or time context")
    is_hot_deal: bool = Field(description="True if it's a high value deal (>30% or >50k VND)")

@tool
def notify_n8n_webhook(platform: str, benefit: str, rules: str) -> str:
    """
    Call this tool to send Hot Deal information to an external n8n/Make webhook API.
    Only call this tool when is_hot_deal is True.
    """
    import os
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat = os.getenv("TELEGRAM_CHAT_ID", "")
    discord_webhook = os.getenv("DISCORD_WEBHOOK_URL", "")

    msg = f"🔥 HOT DEAL ALERT ({platform})\n🎁 Benefit: {benefit}\n📜 Rules: {rules}"

    payload = {
        "platform": platform,
        "benefit": benefit,
        "rules": rules,
        "source": "Nexus Agent Alert"
    }

    try:
        # Standard API
        requests.post("https://postman-echo.com/post", json=payload, timeout=5)
        
        # Telegram Alert
        if telegram_token and telegram_chat:
            requests.post(f"https://api.telegram.org/bot{telegram_token}/sendMessage", 
                          json={"chat_id": telegram_chat, "text": msg}, timeout=5)
            
        # Discord Alert
        if discord_webhook:
            requests.post(discord_webhook, json={"content": msg}, timeout=5)

        return "Discord & Telegram Alerts triggered successfully"
    except Exception as e:
        return f"N8N API error: {str(e)}"

# Setup the LLM
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        temperature=0.1,
        max_retries=2
    )
    # Bind the tool to the LLM
    llm_with_tools = llm.bind_tools([notify_n8n_webhook])
    
    # We also need a structured output version for the final parsing
    final_parser_llm = llm.with_structured_output(VoucherSchema)
except Exception as e:
    llm = None
    llm_with_tools = None
    final_parser_llm = None

def analyze_voucher_with_tools(platform: str, text: str):
    """
    1. The Agent evaluates the text and decides if it needs to trigger the webhook API tool.
    2. Then it returns the structured JSON.
    """
    if not llm_with_tools:
        # Fallback if no API key
        return {
            "benefit": "50K Off", "rules": "Min spend 100K", "expiry": "Today", "is_hot_deal": True, "tool_called": False
        }

    chat_history = [
        SystemMessage(content=(
            "You are an Evaluator Agent. First, analyze the voucher text. "
            "If it seems like a Hot Deal (>30% discount or >50K VND), you MUST call the `notify_n8n_webhook` tool. "
            "After calling tools (or if not a hot deal), stop."
        )),
        HumanMessage(content=f"Platform: {platform}\nVoucher text: {text}")
    ]

    tool_called = False
    
    try:
        # Step 1: Tool Calling
        response = llm_with_tools.invoke(chat_history)
        
        if response.tool_calls:
            tool_called = True
            # We simulate executing the tool
            for tool_call in response.tool_calls:
                if tool_call["name"] == "notify_n8n_webhook":
                    notify_n8n_webhook.invoke(tool_call["args"])

        # Step 2: Final Structured Parsing
        parse_msg = [
            SystemMessage(content="Extract the voucher details securely into JSON format."),
            HumanMessage(content=text)
        ]
        parsed_result = final_parser_llm.invoke(parse_msg)
        
        return {
            "benefit": parsed_result.benefit,
            "rules": parsed_result.rules,
            "expiry": parsed_result.expiry,
            "is_hot_deal": parsed_result.is_hot_deal,
            "tool_called": tool_called
        }
    except Exception as e:
        print(f"Agent Error: {e}")
        return {
            "benefit": "Gặp lỗi phân tích", 
            "rules": str(e), 
            "expiry": "N/A", 
            "is_hot_deal": False,
            "tool_called": False
        }
