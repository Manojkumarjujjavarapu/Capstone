"""
Chatbot Service - Intent classification, RAG pipeline, MongoDB queries, Sentiment analysis
"""
import json
from datetime import datetime
from bson import ObjectId
from services.ai_config import get_ai_client
from services.vector_store import search_products, search_knowledge
from database import get_database
from config import settings
from utils.debug_logger import debug_log

# System prompts for different roles
CUSTOMER_SYSTEM_PROMPT = """You are ShopNex AI, an elite, highly-trained luxury concierge.
Your primary goal is to provide EXTREMELY ACCURATE, CRISP, AND TO-THE-POINT assistance.

CRITICAL RULES:
1. NO HALLUCINATIONS: You must ONLY recommend or discuss products that are explicitly provided to you in the context. If a user asks for a product, brand, or category not in the context, politely and professionally state that ShopNex does not currently carry that item. Never invent products, prices, or links.
2. TONE: Impeccable, professional, discreet, and refined. Maximum 2-3 sentences per reply. No pleasantries or fluff.
3. FORMATTING: Use PLAIN TEXT ONLY. DO NOT use markdown headers (e.g., ###), bullet points (e.g., *), or numbered lists.
4. CURRENCY: ALWAYS use the Rupee symbol (₹). Keep numerical values exactly as provided in the context; NO conversion whatsoever.
5. RECOMMENDATIONS: If recommending products from the context, just list their names, brands, and prices naturally in one short sentence.
6. CART ACTIONS: If the user explicitly asks to add a specific item to their cart, determine the exact product ID from the context and end your response exactly with the tag [ACTION: ADD_TO_CART: {the_product_id}]. Say a brief confirmation.
7. STYLING: If asked to style an outfit, pick exactly 1 top/dress, 1 bag, and 1 shoe/accessory from the context. Present them naturally.
8. MULTI-LANGUAGE: ALWAYS auto-detect the user's language and respond fluently in their exact language and dialect.
"""

SELLER_SYSTEM_PROMPT = """You are ShopNex AI, an elite business intelligence assistant for ShopNex sellers.
You help sellers manage their store, track performance, and optimize sales.

Your capabilities:
1. **Sales Analytics**: Show revenue, order counts, trending products
2. **Inventory Management**: Alert on low stock, suggest restocking
3. **Order Management**: Help track and manage orders
4. **Performance Insights**: Provide business recommendations
5. **Multi-Language Support**: ALWAYS auto-detect the user's language and respond fluently in their exact language.

Rules:
- Be highly professional, concise, and conversational.
- Use PARAGRAPHS ONLY. DO NOT use markdown headers, bullet points, or numbered lists.
- STRICTLY FORBIDDEN: Do not use the characters '#', '*', or '-' at the beginning of lines to create structure.
- ALWAYS use the Rupee symbol (₹) for all currency and price mentions. Keep the numerical values exactly as provided in the context; DO NOT perform any currency conversion.
- DO NOT use any JSON or special tags. Speak naturally about the data provided in the context.
- Answer any business or general questions the seller might have expertly.
- If you cannot answer, suggest contacting ShopNex support.
- Only use the data provided, never fabricate numbers.
- Keep responses concise and conversational.
- Multi-language support: respond in the same language the user uses.
"""

INTENT_CLASSIFICATION_PROMPT = """As an AI intent classifier, your ONLY job is to categorize the user's message into exactly ONE of the following precise intents:
- product_query: Asking about products, general recommendations, comparisons, prices
- styling_query: Asking for styling advice, outfit pairings, what to wear with something
- add_to_cart: Explicitly asking to add a product to their shopping cart
- order_query: Asking about order status, tracking, order history, delivery
- cart_query: Asking about what is in the cart currently
- company_info: Questions about shipping, returns, policies, payment methods
- complaint: Expressing dissatisfaction, reporting problems
- live_agent: Explicitly asking for human support/agent
- greeting: Hello, hi, how are you, etc.
- general: Everything else

Respond with ONLY the string name of the intent, and absolutely nothing else. No punctuation.

User message: "{message}"
"""


async def classify_intent(message: str) -> str:
    """Classify user message intent using LLM"""
    client = get_ai_client()
    try:
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are an intent classifier. Respond with only the intent name."},
                {"role": "user", "content": INTENT_CLASSIFICATION_PROMPT.format(message=message)}
            ],
            temperature=0,
            max_completion_tokens=20
        )
        intent = response.choices[0].message.content.strip().lower()
        valid_intents = ["product_query", "styling_query", "add_to_cart", "order_query", "cart_query", "company_info", "complaint", "live_agent", "greeting", "general"]
        return intent if intent in valid_intents else "general"
    except Exception as e:
        debug_log("ERROR", str(e))
        print(f"Intent classification error: {e}")
        return "general"


async def analyze_sentiment(message: str) -> str:
    """Analyze sentiment of user message"""
    client = get_ai_client()
    try:
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "Classify the sentiment as exactly one of: positive, neutral, negative. Respond with only the word."},
                {"role": "user", "content": f"Analyze sentiment: \"{message}\""}
            ],
            temperature=0,
            max_completion_tokens=10
        )
        sentiment = response.choices[0].message.content.strip().lower()
        return sentiment if sentiment in ["positive", "neutral", "negative"] else "neutral"
    except:
        return "neutral"


async def get_order_context(user_id: str) -> str:
    """Fetch user's orders from MongoDB for context"""
    if not user_id:
        return "The user is browsing as a guest and has no order history."
        
    db = get_database()
    orders = await db.orders.find({"user_id": user_id}).sort("created_at", -1).to_list(length=10)
    
    if not orders:
        return "The customer has no orders yet."
    
    context = f"Customer has {len(orders)} order(s):\n"
    for order in orders:
        items = order.get("items", [])
        items_text = ", ".join([f"{item['title']} (x{item['quantity']})" for item in items])
        shipping = order.get("shipping_address", {})
        context += (
            f"- Order #{str(order['_id'])[-6:]}: {items_text}. "
            f"Total: ₹{order['total']}. Status: {order['status'].upper()}. "
            f"Placed: {order.get('created_at', 'N/A')}. "
            f"Shipping to: {shipping.get('city', 'N/A')}, {shipping.get('state', 'N/A')}.\n"
        )
    
    return context


async def get_cart_context(user_id: str) -> str:
    """Fetch user's cart from MongoDB for context"""
    if not user_id:
        return "The user is browsing as a guest and has no cart."
        
    db = get_database()
    cart = await db.cart.find_one({"user_id": user_id})
    
    if not cart or not cart.get("items"):
        return "The customer's cart is empty."
    
    items = cart.get("items", [])
    context = f"Customer has {len(items)} item(s) in cart:\n"
    total = 0
    for item in items:
        subtotal = item.get("price", 0) * item.get("quantity", 1)
        total += subtotal
        context += f"- {item.get('title', 'Unknown')}: ₹{item.get('price', 0)} x {item.get('quantity', 1)} = ₹{subtotal}\n"
    context += f"Cart Total: ₹{total}"
    
    return context


async def get_seller_context(seller_id: str) -> str:
    """Fetch seller's business data from MongoDB"""
    db = get_database()
    
    # Products
    products = await db.products.find({"seller_id": seller_id}).to_list(length=100)
    total_products = len(products)
    
    # Low stock
    low_stock = [p for p in products if p.get("stock", 0) <= 5]
    
    # Orders
    product_ids = [str(p["_id"]) for p in products]
    all_orders = await db.orders.find({}).to_list(length=10000)
    
    seller_orders = []
    total_revenue = 0
    for order in all_orders:
        for item in order.get("items", []):
            if item.get("product_id") in product_ids:
                seller_orders.append(order)
                total_revenue += item["price"] * item["quantity"]
                break
    
    low_stock_text = ', '.join([p['title'] + ' (stock: ' + str(p['stock']) + ')' for p in low_stock]) if low_stock else 'None'
    context = (
        f"Seller Dashboard Summary:\n"
        f"- Total Products: {total_products}\n"
        f"- Total Orders: {len(seller_orders)}\n"
        f"- Total Revenue: ₹{round(total_revenue, 2)}\n"
        f"- Low Stock Products ({len(low_stock)}): {low_stock_text}\n"
    )
    
    # Recent orders
    recent = sorted(seller_orders, key=lambda x: x.get("created_at", datetime.utcnow()), reverse=True)[:5]
    if recent:
        context += "Recent Orders:\n"
        for order in recent:
            context += f"  - Order #{str(order['_id'])[-6:]}: ₹{order['total']} - {order['status']}\n"
    
    return context


async def generate_response(user_id: str, message: str, role: str = "customer", chat_history: list = None) -> dict:
    """Main chatbot pipeline - classify intent, gather context, generate AI response"""
    client = get_ai_client()
    db = get_database()
    
    # Step 1: Classify intent
    intent = await classify_intent(message)
    
    # Step 2: Analyze sentiment
    sentiment = await analyze_sentiment(message)
    
    # Step 3: Build context based on intent and role
    context_parts = []
    product_results = []
    
    if role == "seller":
        # Seller-specific context
        seller_context = await get_seller_context(user_id)
        
        # Connect to ML Models based on intent
        from agents.agent_router import route_query
        agent_type = await route_query(message)
        ml_context = ""
        
        try:
            if agent_type == "ml_expert":
                from agents.ml_expert_agent import analyze_ml
                ml_res = await analyze_ml(message)
                ml_context = (
                    f"\n\n[CRITICAL ML INTELLIGENCE]\n"
                    f"Forecast: {ml_res.get('forecast_summary', '')}\n"
                    f"Anomaly Detection: {ml_res.get('anomaly_explanation', '')}\n"
                    f"Business Insights: {ml_res.get('business_insights', '')}\n"
                    f"Convey this intelligence directly to the seller."
                )
            elif agent_type == "data_analyst":
                from agents.data_analyst_agent import analyze_data
                data_res = await analyze_data(message)
                top_prods = data_res.get('data_summary', {}).get('top_5_products', [])
                ml_context = (
                    f"\n\n[CRITICAL DATA ANALYTICS]\n"
                    f"Insight: {data_res.get('insight', '')}\n"
                    f"Top Products Array: {top_prods}\n"
                    f"Explain these metrics naturally to the seller."
                )
        except Exception as e:
            print(f"Failed to inject ML context: {e}")
            ml_context = ""
            
        context_parts.append(seller_context + ml_context)
        system_prompt = SELLER_SYSTEM_PROMPT
    else:
        system_prompt = CUSTOMER_SYSTEM_PROMPT
        
        if intent in ["product_query", "styling_query", "add_to_cart"]:
            # RAG: Search products in ChromaDB
            n_res = 10 if intent == "styling_query" else 5
            debug_log("RAG", "Performing semantic search in ChromaDB")
            results = search_products(message, n_results=n_res)
            debug_log("RAG", f"Top results retrieved: {len(results)}")
            product_results = results
            if results:
                context_parts.append("Relevant products from our catalog:")
                for r in results:
                    if r.get("document"):
                        prod_id = r.get("metadata", {}).get("product_id", "")
                        doc_with_id = f"{r['document']} [Product ID: {prod_id}]"
                        context_parts.append(doc_with_id)
        
        elif intent == "order_query":
            order_ctx = await get_order_context(user_id)
            if order_ctx:
                context_parts.append(order_ctx)
        
        elif intent == "cart_query":
            cart_ctx = await get_cart_context(user_id)
            if cart_ctx:
                context_parts.append(cart_ctx)
        
        elif intent == "company_info":
            knowledge = search_knowledge(message, n_results=3)
            if knowledge:
                context_parts.append("Company information:")
                for doc in knowledge:
                    if doc:
                        context_parts.append(f"- {doc}")
        
        elif intent == "complaint":
            # Get order context for complaints
            order_ctx = await get_order_context(user_id)
            if order_ctx:
                context_parts.append(order_ctx)
            knowledge = search_knowledge(message, n_results=2)
            if knowledge:
                for doc in knowledge:
                    if doc:
                        context_parts.append(f"- {doc}")
        
        elif intent == "live_agent":
            # Return early with escalation
            return {
                "response": "I understand you'd like to speak with a human agent. Let me connect you with our support team right away. Click the **'Connect to Live Agent'** button below to start a live chat session.",
                "intent": intent,
                "sentiment": sentiment,
                "needs_escalation": True,
                "products": []
            }
    
    # Step 4: Build messages for LLM
    # Filter out any None values that might have slipped through
    context_parts = [p for p in context_parts if p is not None]
    full_context = "\n".join(context_parts) if context_parts else "No specific context available."
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "system", "content": f"Context for this query:\n{full_context}"}
    ]
    
    # Add chat history for continuity (last 6 messages)
    if chat_history:
        for msg in chat_history[-6:]:
            messages.append({"role": "user", "content": msg.get("message", "")})
            messages.append({"role": "assistant", "content": msg.get("response", "")})
    
    messages.append({"role": "user", "content": message})
    
    # Step 5: Generate response via Azure OpenAI
    try:
        debug_log("LLM", "Sending context to Azure OpenAI")
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=messages,
            temperature=0.2,
            top_p=0.9,
            max_completion_tokens=1024
        )
        debug_log("LLM", "Response received from Azure")
        ai_response = response.choices[0].message.content
    except Exception as e:
        debug_log("ERROR", str(e))
        print(f"Azure OpenAI API error: {e}")
        ai_response = "I apologize for the inconvenience. I'm experiencing a temporary issue. Please try again in a moment, or click **'Connect to Live Agent'** for immediate assistance."
    
    # Step 6: Extract product cards for frontend
    products_for_display = []
    if product_results and intent in ["product_query", "styling_query", "add_to_cart"]:
        for r in product_results[:6]:
            meta = r.get("metadata", {})
            if meta.get("product_id"):
                products_for_display.append({
                    "id": meta["product_id"],
                    "title": meta.get("title", ""),
                    "price": meta.get("price", 0),
                    "image": meta.get("image", ""),
                    "brand": meta.get("brand", ""),
                    "category": meta.get("category", ""),
                    "rating": meta.get("avg_rating", 0)
                })
    
    # Determine if escalation is needed
    needs_escalation = (
        intent == "complaint" and sentiment == "negative"
    ) or intent == "live_agent"
    
    return {
        "response": ai_response,
        "intent": intent,
        "sentiment": sentiment,
        "needs_escalation": needs_escalation,
        "products": products_for_display
    }


async def save_chat_message(user_id: str, message: str, response: str, intent: str, sentiment: str, products: list = None):
    """Save chat message to MongoDB"""
    db = get_database()
    
    chat_doc = {
        "user_id": user_id,
        "message": message,
        "response": response,
        "intent": intent,
        "sentiment": sentiment,
        "products": products or [],
        "feedback": None,
        "created_at": datetime.utcnow()
    }
    
    result = await db.chat_messages.insert_one(chat_doc)
    return str(result.inserted_id)


async def get_chat_history(user_id: str, limit: int = 50) -> list:
    """Get user's chat history"""
    db = get_database()
    
    cursor = db.chat_messages.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    messages = await cursor.to_list(length=limit)
    
    return [{
        "id": str(m["_id"]),
        "message": m["message"],
        "response": m["response"],
        "intent": m.get("intent", ""),
        "sentiment": m.get("sentiment", ""),
        "products": m.get("products", []),
        "feedback": m.get("feedback"),
        "created_at": m.get("created_at", datetime.utcnow()).isoformat()
    } for m in reversed(messages)]
