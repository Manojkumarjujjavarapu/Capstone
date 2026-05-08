from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import uuid
import aiofiles

from config import settings
from database import connect_to_mongo, close_mongo_connection, get_database
from routes import auth, products, cart, orders, seller, payment
from routes import chatbot, admin, data, ml, agent
from ml.utils.model_loader import are_models_loaded
from ml.train_all import train_models
import logging
import time
from fastapi import Request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("shopnex.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Seed sample data if database is empty
    await seed_data()
    
    # Initialize AI services
    try:
        from services.ai_config import init_ai
        from services.vector_store import sync_products_to_vectorstore
        init_ai()
        await sync_products_to_vectorstore()
        print("✅ AI Chatbot ready")
    except Exception as e:
        print(f"⚠️ AI initialization warning: {e}")
        print("⚠️ Chatbot will run in limited mode. Set GROQ_API_KEY in .env")
        
    # Apply ML auto-augmentation patch
    from ml.utils.auto_ml_patch import patch_ml_agent
    patch_ml_agent()
        
    # Auto-bootstrap ML models
    if not are_models_loaded():
        print("⚙️ ML Models not found. Bootstrapping training...")
        await train_models()
    else:
        print("✅ ML Models ready")
    
    yield
    
    # Shutdown
    await close_mongo_connection()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS - dynamic origins from environment
cors_origins_env = os.environ.get("CORS_ORIGINS", "")
if cors_origins_env == "*":
    cors_origins = ["*"]
elif cors_origins_env:
    cors_origins = [o.strip() for o in cors_origins_env.split(",")]
else:
    cors_origins = [
        "http://localhost:5173", 
        "http://localhost:5174", 
        "http://localhost:3000", 
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}ms")
    return response

# Static files for uploads
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(seller.router)
app.include_router(payment.router)
app.include_router(chatbot.router)
app.include_router(admin.router)
app.include_router(data.router)
app.include_router(ml.router)
from routes import ml_routes
app.include_router(ml_routes.router, prefix="/api/ml")
app.include_router(agent.router)

# Live chat routes
from services.live_chat import send_customer_message, get_ticket_messages
from middleware.auth import get_current_user

@app.post("/api/live-chat/{ticket_id}/message")
async def live_chat_send(ticket_id: str, body: dict, current_user: dict = Depends(get_current_user)):
    message = body.get("message", "")
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
    success = await send_customer_message(ticket_id, current_user["id"], current_user.get("name", "Customer"), message)
    if not success:
        raise HTTPException(status_code=404, detail="Ticket not found or access denied")
    return {"success": True}

@app.get("/api/live-chat/{ticket_id}")
async def live_chat_get(ticket_id: str, current_user: dict = Depends(get_current_user)):
    # Admin/seller can see any ticket, customer only their own
    user_id = None if current_user.get("role") in ["admin", "seller"] else current_user["id"]
    data = await get_ticket_messages(ticket_id, user_id)
    if not data:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return data


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "ai_enabled": bool(settings.GROQ_API_KEY)
    }

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "ai_enabled": bool(settings.GROQ_API_KEY)}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, filename)
    
    async with aiofiles.open(filepath, "wb") as f:
        content = await file.read()
        await f.write(content)
    
    return {"url": f"/uploads/{filename}", "filename": filename}

async def seed_data():
    """Seed sample products if the database is empty"""
    db = get_database()
    
    count = await db.products.count_documents({})
    if count > 0:
        # Check if we need to seed admin user
        admin_exists = await db.users.find_one({"role": "admin"})
        if not admin_exists:
            await _seed_admin(db)
        return
    
    import random
    from passlib.context import CryptContext
    from datetime import datetime
    
    # Import all product data from the data package
    from data.sellers import SELLERS
    from data.shopnex_products import SHOPNEX_PRODUCTS
    from data.hermes_products import HERMES_PRODUCTS
    from data.chanel_products import CHANEL_PRODUCTS
    from data.gucci_products import GUCCI_PRODUCTS
    from data.swarovski_products import SWAROVSKI_PRODUCTS
    from data.zara_products import ZARA_PRODUCTS
    
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    # Map seller keys to their product lists
    seller_product_map = {
        "shopnex": SHOPNEX_PRODUCTS,
        "hermes": HERMES_PRODUCTS,
        "chanel": CHANEL_PRODUCTS,
        "gucci": GUCCI_PRODUCTS,
        "swarovski": SWAROVSKI_PRODUCTS,
        "zara": ZARA_PRODUCTS,
    }
    
    # Review templates for realistic variety
    review_templates = [
        {"user_name": "Luxury Connoisseur", "rating": 5, "comment": "Absolutely exquisite craftsmanship. Worth every rupee."},
        {"user_name": "Verified Buyer", "rating": 4, "comment": "Beautiful product, fast delivery and premium packaging."},
        {"user_name": "Fashion Enthusiast", "rating": 5, "comment": "Stunning quality! Exactly as described on the website."},
        {"user_name": "Happy Customer", "rating": 4, "comment": "Great quality, authentic product. Highly recommend this seller."},
        {"user_name": "Style Expert", "rating": 5, "comment": "Perfect addition to my collection. The quality is phenomenal."},
        {"user_name": "Premium Shopper", "rating": 4, "comment": "Excellent product and service. Will definitely buy again."},
        {"user_name": "Gift Buyer", "rating": 5, "comment": "Bought as a gift and it was a huge hit. Superb presentation."},
        {"user_name": "First Timer", "rating": 4, "comment": "My first luxury purchase here. Impressed with the experience."},
        {"user_name": "Repeat Customer", "rating": 5, "comment": "My third order from this store. Never disappoints!"},
        {"user_name": "Design Lover", "rating": 4, "comment": "The design and attention to detail is truly world-class."},
    ]
    
    total_products = 0
    seller_ids = {}
    
    # Create all sellers
    for seller_info in SELLERS:
        seller_doc = {
            "name": seller_info["name"],
            "email": seller_info["email"],
            "password": pwd_context.hash(seller_info["password"]),
            "role": "seller",
            "phone": seller_info["phone"],
            "address": seller_info["address"],
            "avatar": "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        result = await db.users.insert_one(seller_doc)
        seller_ids[seller_info["key"]] = {
            "id": str(result.inserted_id),
            "name": seller_info["name"]
        }
        print(f"  ✅ Created seller: {seller_info['name']} ({seller_info['email']} / {seller_info['password']})")
    
    # Create a demo customer
    customer_doc = {
        "name": "John Doe",
        "email": "john@example.com",
        "password": pwd_context.hash("customer123"),
        "role": "customer",
        "phone": "+91 9876543211",
        "address": None,
        "avatar": "",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    await db.users.insert_one(customer_doc)
    
    # Create admin user
    await _seed_admin(db, pwd_context)
    
    # Seed products for each seller
    for seller_key, products_list in seller_product_map.items():
        seller = seller_ids[seller_key]
        all_products = []
        
        for product in products_list:
            # Pick 2-3 random reviews
            num_reviews = random.randint(2, 3)
            selected_reviews = random.sample(review_templates, num_reviews)
            reviews = [
                {
                    "user_id": f"demo_{i}",
                    "user_name": r["user_name"],
                    "rating": r["rating"],
                    "comment": r["comment"],
                    "created_at": datetime.utcnow()
                }
                for i, r in enumerate(selected_reviews)
            ]
            
            product_doc = {**product}
            product_doc["seller_id"] = seller["id"]
            product_doc["seller_name"] = seller["name"]
            product_doc["reviews"] = reviews
            product_doc["avg_rating"] = round(sum(r["rating"] for r in reviews) / len(reviews), 1)
            product_doc["num_reviews"] = len(reviews)
            product_doc["created_at"] = datetime.utcnow()
            product_doc["updated_at"] = datetime.utcnow()
            all_products.append(product_doc)
        
        if all_products:
            await db.products.insert_many(all_products)
            total_products += len(all_products)
            print(f"  ✅ Seeded {len(all_products)} products for {seller['name']}")
    
    print(f"\n✅ Total: Seeded {total_products} products across {len(SELLERS)} sellers")
    print(f"✅ Demo customer: john@example.com / customer123")
    print(f"✅ Demo admin: admin@shopnex.com / admin123")


async def _seed_admin(db, pwd_context=None):
    """Seed admin user"""
    if pwd_context is None:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    
    from datetime import datetime
    admin_exists = await db.users.find_one({"email": "admin@shopnex.com"})
    if not admin_exists:
        admin_doc = {
            "name": "ShopNex Admin",
            "email": "admin@shopnex.com",
            "password": pwd_context.hash("admin123"),
            "role": "admin",
            "phone": "+91 9876543200",
            "address": {"street": "1 Admin Plaza", "city": "Mumbai", "state": "Maharashtra", "zip_code": "400001", "country": "India"},
            "avatar": "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        await db.users.insert_one(admin_doc)
        print("✅ Admin user created: admin@shopnex.com / admin123")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)
