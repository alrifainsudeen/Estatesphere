import os
import re
import json
import urllib.request
import urllib.error

# ---------------------------------------------------------------------------
# Rule-based fallback responses
# ---------------------------------------------------------------------------

GREETINGS = ['hello', 'hi', 'hey', 'howdy', 'hola', 'greetings', 'good morning', 'good evening', 'good afternoon']
FAREWELLS = ['bye', 'goodbye', 'see you', 'take care', 'farewell', 'cya']
THANKS = ['thank you', 'thanks', 'thx', 'thank u', 'many thanks', 'appreciate']

FAQ = {
    r'(buy|purchase|buying).*(property|house|home|flat|apartment)': (
        "To buy a property on EstateSphere:\n"
        "1. Browse listings under the 'For Sale' filter.\n"
        "2. Click on a property to see full details.\n"
        "3. Use the 'Schedule Visit' button to contact the owner/agent.\n"
        "4. Our team will assist you through the process!"
    ),
    r'(rent|renting|lease).*(property|house|home|flat|apartment)': (
        "Looking to rent? Here's how:\n"
        "1. Go to Listings and select 'For Rent'.\n"
        "2. Filter by city, type, and budget.\n"
        "3. Contact the agent/owner directly.\n"
        "Rental agreements are handled between parties, but we verify listings for safety."
    ),
    r'(list|sell|add|post).*(property|house|home|flat)': (
        "To list your property on EstateSphere:\n"
        "1. Register and set your role to 'Owner' or 'Agent'.\n"
        "2. Click 'Add Property' from your dashboard.\n"
        "3. Fill in details, upload photos, and submit for approval.\n"
        "4. Our admins review and publish your listing."
    ),
    r'(register|sign up|create account|new account)': (
        "Creating an account is easy!\n"
        "1. Click 'Register' in the top navbar.\n"
        "2. Fill in your name, email, and password.\n"
        "3. Choose your role: Buyer, Owner, or Agent.\n"
        "You're good to go! 🎉"
    ),
    r'(login|sign in|log in)': (
        "To log in:\n"
        "1. Click 'Login' in the navbar.\n"
        "2. Enter your registered email and password.\n"
        "Forgot password? Contact our support team."
    ),
    r'(contact|support|help|email|phone|reach)': (
        "For support, you can:\n"
        "📧 Email us at support@estatesphere.in\n"
        "📞 Call us at +91-98765-43210\n"
        "We're available Mon–Sat, 9 AM to 6 PM IST."
    ),
    r'(price|cost|fee|charge|commission|payment)': (
        "EstateSphere is free to browse!\n"
        "• Listing a property: Free for owners.\n"
        "• Agent commissions: Typically 1–2% of property value (negotiated directly).\n"
        "• No hidden platform fees."
    ),
    r'(verified|safe|trust|fraud|scam|fake)': (
        "Your safety is our priority!\n"
        "• All listings go through admin approval.\n"
        "• Agents are verified with documentation.\n"
        "• Report suspicious listings using the flag button on any property."
    ),
    r'(location|city|area|where|available|india|state)': (
        "EstateSphere covers properties across India 🇮🇳\n"
        "Popular cities: Mumbai, Delhi, Bengaluru, Chennai, Hyderabad, Pune, Kolkata, and more!\n"
        "Use the search bar to filter by city or area."
    ),
    r'(dashboard|profile|account|settings)': (
        "Your dashboard gives you:\n"
        "• An overview of your listings or enquiries.\n"
        "• Property analytics (for owners/agents).\n"
        "• Profile management and notifications.\n"
        "Access it by clicking your name/avatar in the navbar."
    ),
    r'(commercial|office|shop|warehouse|industry)': (
        "We have a wide range of commercial properties:\n"
        "• Office spaces, shops, showrooms\n"
        "• Warehouses and industrial plots\n"
        "Go to Listings → Filter by 'Commercial' to explore."
    ),
    r'(plot|land|agricultural|farm|acre)': (
        "Looking for land or plots?\n"
        "• Residential plots, agricultural land, NA plots\n"
        "• Filter by 'Land/Plot' under property type in Listings."
    ),
}


def get_rule_based_response(user_message: str) -> str:
    """Return a rule-based response for the given user message."""
    msg = user_message.lower().strip()

    if any(g in msg for g in GREETINGS):
        return (
            "Hello! 👋 Welcome to EstateSphere AI Assistant!\n"
            "I can help you with:\n"
            "• Buying or renting properties\n"
            "• Listing your property\n"
            "• Account & profile help\n"
            "• General real estate queries\n\n"
            "What can I help you with today?"
        )

    if any(f in msg for f in FAREWELLS):
        return "Goodbye! 👋 Feel free to come back anytime. Happy house hunting! 🏡"

    if any(t in msg for t in THANKS):
        return "You're welcome! 😊 Is there anything else I can help you with?"

    for pattern, answer in FAQ.items():
        if re.search(pattern, msg):
            return answer

    if re.search(r'(what is|who are|about|tell me).*(estatesphere|this site|this platform|this app)', msg):
        return (
            "EstateSphere is a unified real estate platform for India 🏙️\n"
            "We connect buyers, sellers, renters, owners, and agents on one trusted platform.\n"
            "Features:\n"
            "• Verified property listings (residential, commercial, land)\n"
            "• Owner & agent dashboards with analytics\n"
            "• Direct enquiry & visit scheduling\n"
            "• Admin-approved listings for safety"
        )

    return (
        "I'm still learning, but I'm here to help! 🤖\n"
        "You can ask me about:\n"
        "• Buying, renting, or listing properties\n"
        "• Registration & account help\n"
        "• Contacting support\n"
        "• Property safety & verification\n\n"
        "Or type your question differently and I'll do my best!"
    )


def get_openrouter_response(user_message: str, history: list) -> str:
    """Return a response from OpenRouter API if key is available."""
    try:
        api_key = os.environ.get('OPENROUTER_API_KEY', '')
        if not api_key:
            return None

        system_prompt = (
            "You are an AI assistant for EstateSphere, a real estate platform in India. "
            "Help users with buying, selling, renting, and listing properties. "
            "Be concise, friendly, and helpful. Format responses with bullet points when listing steps."
        )

        messages = [{"role": "system", "content": system_prompt}]
        for h in history[-6:]:
            role = "user" if h['sender'] == 'user' else "assistant"
            messages.append({"role": role, "content": h['message']})
        messages.append({"role": "user", "content": user_message})

        payload = json.dumps({
            "model": "openai/gpt-3.5-turbo",
            "messages": messages,
            "max_tokens": 400,
            "temperature": 0.7,
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://estatesphere.in",
                "X-Title": "EstateSphere Chatbot",
            },
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["choices"][0]["message"]["content"].strip()

    except Exception:
        return None


def get_bot_response(user_message: str, history: list = None) -> str:
    """Main entry point: try OpenRouter first, fall back to rule-based."""
    if history is None:
        history = []

    ai_response = get_openrouter_response(user_message, history)
    if ai_response:
        return ai_response

    return get_rule_based_response(user_message)
