"""
IntentShop - Enhanced Production Backend
Features: SQLite DB, Claude API, Session Management, Analytics
"""

from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import sqlite3
import json
import re
import os
from datetime import datetime
import hashlib
import logging
from contextlib import contextmanager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="IntentShop API", version="2.0")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
USE_CLAUDE_API = bool(CLAUDE_API_KEY)
DB_PATH = "intentshop.db"

# ==================== DATABASE SETUP ====================

@contextmanager
def get_db():
    """Database connection context manager"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_database():
    """Initialize database with schema"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER DEFAULT 100,
                tags TEXT NOT NULL,
                per_serving INTEGER DEFAULT 1,
                image_url TEXT,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Search history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                query TEXT NOT NULL,
                intent TEXT,
                results_count INTEGER,
                total_price REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Analytics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                event_data TEXT,
                session_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # User preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                session_id TEXT PRIMARY KEY,
                dietary_preferences TEXT,
                budget_range TEXT,
                favorite_categories TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        logger.info("Database initialized successfully")

def seed_database():
    """Seed database with initial product data"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if already seeded
        cursor.execute("SELECT COUNT(*) FROM products")
        if cursor.fetchone()[0] > 0:
            logger.info("Database already seeded")
            return
        
        products = [
            # Breakfast Items
            ("Quaker Oats (1kg)", "breakfast", 180, 100, '["healthy","high-fiber","vegetarian"]', 6, "https://images.unsplash.com/photo-1517673132405-a56a62b18caf?w=400", "Premium rolled oats, rich in fiber"),
            ("Amul Taaza Milk (1L)", "breakfast", 62, 150, '["dairy","protein","vegetarian"]', 4, "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400", "Fresh homogenized toned milk"),
            ("Brown Bread (400g)", "breakfast", 45, 80, '["whole-grain","vegetarian"]', 8, "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400", "100% whole wheat bread"),
            ("Farm Fresh Eggs (6 pcs)", "breakfast", 42, 120, '["protein","non-vegetarian"]', 6, "https://images.unsplash.com/photo-1582722872445-44dc1f3e3b84?w=400", "Farm fresh brown eggs"),
            ("Bananas (1 dozen)", "fruits", 60, 200, '["healthy","potassium","vegan"]', 12, "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400", "Fresh ripe bananas"),
            ("Peanut Butter (500g)", "breakfast", 180, 60, '["protein","healthy-fats","vegetarian"]', 10, "https://images.unsplash.com/photo-1520591316208-0a0c2c83f1ce?w=400", "Creamy peanut butter"),
            ("Honey (500g)", "breakfast", 220, 40, '["natural","sweetener","vegetarian"]', 25, "https://images.unsplash.com/photo-1587049352846-4a222e784578?w=400", "Pure natural honey"),
            ("Cornflakes (500g)", "breakfast", 150, 90, '["quick","vegetarian"]', 10, "https://images.unsplash.com/photo-1590080876876-dee937c20f0d?w=400", "Crispy corn flakes"),
            
            # Staples
            ("Basmati Rice (5kg)", "staples", 450, 100, '["staple","vegan"]', 50, "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400", "Premium aged basmati rice"),
            ("Whole Wheat Atta (5kg)", "staples", 250, 150, '["staple","whole-grain","vegan"]', 50, "https://images.unsplash.com/photo-1628584285210-f0a4aa8b0b3e?w=400", "Stone ground whole wheat flour"),
            ("Toor Dal (1kg)", "pulses", 140, 80, '["protein","vegan","pulses"]', 10, "https://images.unsplash.com/photo-1596464716127-f2a82984de30?w=400", "Premium quality toor dal"),
            ("Moong Dal (1kg)", "pulses", 120, 90, '["protein","vegan","pulses"]', 10, "https://images.unsplash.com/photo-1599909533589-4af8bb5f44ff?w=400", "Yellow moong dal"),
            
            # Protein
            ("Chicken Breast (1kg)", "meat", 280, 50, '["protein","non-vegetarian","lean"]', 4, "https://images.unsplash.com/photo-1604503468506-a8da13d82791?w=400", "Fresh boneless chicken breast"),
            ("Paneer (200g)", "dairy", 80, 70, '["protein","vegetarian","dairy"]', 2, "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400", "Fresh cottage cheese"),
            
            # Vegetables
            ("Potato (2kg)", "vegetables", 60, 200, '["vegan","staple"]', 10, "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400", "Fresh farm potatoes"),
            ("Onion (2kg)", "vegetables", 80, 180, '["vegan","staple"]', 20, "https://images.unsplash.com/photo-1587049352846-4a222e784578?w=400", "Fresh red onions"),
            ("Tomato (1kg)", "vegetables", 40, 150, '["vegan","antioxidant"]', 5, "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400", "Ripe red tomatoes"),
            ("Mixed Vegetables (1kg)", "vegetables", 90, 100, '["healthy","vegan","fiber"]', 5, "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=400", "Seasonal vegetable mix"),
            
            # Healthy Options
            ("Quinoa (500g)", "healthy", 280, 40, '["protein","healthy","vegan","low-gi"]', 5, "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400", "Organic white quinoa"),
            ("Chia Seeds (200g)", "healthy", 180, 60, '["omega-3","healthy","vegan"]', 20, "https://images.unsplash.com/photo-1606665664109-6d0b4d285b0a?w=400", "Premium chia seeds"),
            ("Greek Yogurt (400g)", "dairy", 120, 50, '["protein","probiotic","vegetarian"]', 4, "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400", "Thick Greek yogurt"),
            
            # Diabetic-Friendly
            ("Brown Rice (2kg)", "staples", 180, 70, '["low-gi","vegan","diabetic-friendly"]', 20, "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400", "Organic brown rice"),
            ("Multigrain Atta (5kg)", "staples", 320, 60, '["low-gi","vegan","diabetic-friendly"]', 50, "https://images.unsplash.com/photo-1628584285210-f0a4aa8b0b3e?w=400", "7-grain multigrain flour"),
            ("Stevia Sweetener (100g)", "condiments", 180, 80, '["zero-calorie","diabetic-friendly","vegan"]', 100, "https://images.unsplash.com/photo-1587049352846-4a222e784578?w=400", "Natural stevia sweetener"),
            
            # Condiments & Essentials
            ("Sunflower Oil (1L)", "cooking", 140, 100, '["cooking","vegan"]', 50, "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400", "Refined sunflower oil"),
            ("Almonds (200g)", "snacks", 180, 50, '["healthy","protein","vegan"]', 8, "https://images.unsplash.com/photo-1508736793122-f516e3ba5569?w=400", "Premium California almonds"),
        ]
        
        cursor.executemany('''
            INSERT INTO products (name, category, price, stock, tags, per_serving, image_url, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', products)
        
        conn.commit()
        logger.info(f"Database seeded with {len(products)} products")

# Initialize database on startup
init_database()
seed_database()

# ==================== MODELS ====================

class SearchQuery(BaseModel):
    query: str
    session_id: Optional[str] = None

class Intent(BaseModel):
    original_query: str
    category: Optional[str] = None
    budget: Optional[float] = None
    duration_days: Optional[int] = None
    people_count: int = 1
    must_have: List[str] = []
    preferences: List[str] = []
    constraints: List[str] = []
    meal_type: Optional[str] = None
    confidence: float = 0.0

class Product(BaseModel):
    id: int
    name: str
    category: str
    price: float
    stock: int
    tags: List[str]
    per_serving: int
    image_url: Optional[str] = None
    description: Optional[str] = None

class ProductBundle(BaseModel):
    products: List[Dict]
    total_price: float
    reasoning: str
    budget_status: str
    alternative_bundles: List[Dict] = []

class UserPreferences(BaseModel):
    session_id: str
    dietary_preferences: List[str] = []
    budget_range: Optional[Dict[str, float]] = None
    favorite_categories: List[str] = []

# ==================== CLAUDE API INTEGRATION ====================

async def parse_intent_with_claude(query: str) -> Intent:
    """Use Claude API for advanced intent parsing"""
    if not USE_CLAUDE_API:
        logger.warning("Claude API key not configured, falling back to regex parser")
        return parse_intent_local(query)
    
    try:
        import anthropic
        
        client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
        
        prompt = f"""Parse this shopping query and extract structured intent as JSON:

Query: "{query}"

Extract and return ONLY a JSON object with these fields:
- category: one of [breakfast, lunch, dinner, snacks, groceries, healthy, fitness]
- budget: numeric value (if mentioned)
- duration_days: number of days (if mentioned, convert weeks to days)
- people_count: number of people (default 1)
- preferences: array of preferences like ["healthy", "protein", "vegan", "vegetarian", "quick", "diabetic-friendly"]
- constraints: array like ["no-meat", "no-dairy", "no-gluten"]
- meal_type: breakfast/lunch/dinner/snacks
- confidence: your confidence in this parsing (0-1)

Return ONLY valid JSON, no explanation."""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text.strip()
        # Remove markdown code blocks if present
        response_text = re.sub(r'^```json\s*|\s*```$', '', response_text, flags=re.MULTILINE)
        
        parsed = json.loads(response_text)
        
        intent = Intent(
            original_query=query,
            category=parsed.get('category'),
            budget=parsed.get('budget'),
            duration_days=parsed.get('duration_days'),
            people_count=parsed.get('people_count', 1),
            preferences=parsed.get('preferences', []),
            constraints=parsed.get('constraints', []),
            meal_type=parsed.get('meal_type'),
            confidence=parsed.get('confidence', 0.9)
        )
        
        logger.info(f"Claude API parsed intent with {intent.confidence} confidence")
        return intent
        
    except Exception as e:
        logger.error(f"Claude API error: {str(e)}, falling back to regex parser")
        return parse_intent_local(query)

def parse_intent_local(query: str) -> Intent:
    """Fallback regex-based intent parser"""
    query_lower = query.lower()
    
    intent = Intent(original_query=query, confidence=0.7)
    
    # Extract budget
    budget_patterns = [
        r'(?:under|below|within|max|maximum|budget|less than)\s*[₹rs\.?\s]*(\d+(?:,?\d+)*(?:k)?)',
        r'[₹rs\.?\s]*(\d+(?:,?\d+)*(?:k)?)\s*(?:budget|max|maximum|limit)',
        r'₹\s*(\d+(?:,?\d+)*(?:k)?)'
    ]
    
    for pattern in budget_patterns:
        match = re.search(pattern, query_lower)
        if match:
            budget_str = match.group(1).replace(',', '')
            if 'k' in budget_str.lower():
                intent.budget = float(budget_str.lower().replace('k', '')) * 1000
            else:
                intent.budget = float(budget_str)
            break
    
    # Extract duration
    duration_patterns = [
        r'(\d+)\s*(?:day|days)',
        r'(\d+)\s*(?:week|weeks)',
    ]
    
    for pattern in duration_patterns:
        match = re.search(pattern, query_lower)
        if match:
            days = int(match.group(1))
            if 'week' in query_lower:
                days *= 7
            intent.duration_days = days
            break
    
    # Extract people count
    people_patterns = [
        r'for\s+(\d+)\s+(?:people|person|persons)',
    ]
    
    for pattern in people_patterns:
        match = re.search(pattern, query_lower)
        if match:
            intent.people_count = int(match.group(1))
            break
    
    # Category detection
    if any(word in query_lower for word in ['breakfast', 'morning']):
        intent.category = 'breakfast'
        intent.meal_type = 'breakfast'
    elif any(word in query_lower for word in ['lunch', 'dinner', 'meal']):
        intent.category = 'meal'
    elif any(word in query_lower for word in ['snack']):
        intent.category = 'snacks'
    elif any(word in query_lower for word in ['grocery', 'groceries', 'shopping', 'week']):
        intent.category = 'groceries'
    
    # Preferences
    if any(word in query_lower for word in ['healthy', 'health']):
        intent.preferences.append('healthy')
    if 'vegan' in query_lower:
        intent.preferences.append('vegan')
        intent.constraints.append('no-animal-products')
    if any(word in query_lower for word in ['vegetarian', 'veg']):
        intent.preferences.append('vegetarian')
        intent.constraints.append('no-meat')
    if any(word in query_lower for word in ['protein', 'high protein']):
        intent.preferences.append('protein')
    if any(word in query_lower for word in ['diabetic', 'diabetes', 'low gi']):
        intent.preferences.append('diabetic-friendly')
        intent.must_have.append('low-gi')
    
    return intent

# ==================== PRODUCT MATCHING ====================

def get_products_from_db(filters: Dict[str, Any] = None) -> List[Product]:
    """Fetch products from database with optional filters"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM products WHERE stock > 0"
        params = []
        
        if filters:
            if filters.get('category'):
                query += " AND category = ?"
                params.append(filters['category'])
            if filters.get('max_price'):
                query += " AND price <= ?"
                params.append(filters['max_price'])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        products = []
        for row in rows:
            product = Product(
                id=row['id'],
                name=row['name'],
                category=row['category'],
                price=row['price'],
                stock=row['stock'],
                tags=json.loads(row['tags']),
                per_serving=row['per_serving'],
                image_url=row['image_url'],
                description=row['description']
            )
            products.append(product)
        
        return products

def match_products(intent: Intent) -> ProductBundle:
    """Match products to intent with smart bundling"""
    
    all_products = get_products_from_db()
    matched_products = []
    reasoning_parts = []
    
    # Filter by constraints
    available_products = all_products
    
    if 'no-meat' in intent.constraints or 'vegetarian' in intent.preferences:
        available_products = [p for p in available_products if 'non-vegetarian' not in p.tags]
        reasoning_parts.append("Filtered for vegetarian options")
    
    if 'no-animal-products' in intent.constraints or 'vegan' in intent.preferences:
        available_products = [p for p in available_products 
                            if 'vegan' in p.tags or ('vegetarian' in p.tags and p.category != 'dairy')]
        reasoning_parts.append("Filtered for vegan options")
    
    # Category-specific bundling
    if intent.category == 'breakfast' and intent.duration_days:
        reasoning_parts.append(f"Creating {intent.duration_days}-day breakfast plan")
        
        core_items = []
        if 'healthy' in intent.preferences:
            # Find products by matching tags
            oats = next((p for p in available_products if 'oats' in p.name.lower()), None)
            bananas = next((p for p in available_products if 'banana' in p.name.lower()), None)
            milk = next((p for p in available_products if 'milk' in p.name.lower()), None)
            
            if oats: core_items.append(oats)
            if bananas: core_items.append(bananas)
            if milk: core_items.append(milk)
            
            if 'protein' in intent.preferences:
                eggs = next((p for p in available_products if 'egg' in p.name.lower() and 'no-meat' not in intent.constraints), None)
                peanut_butter = next((p for p in available_products if 'peanut butter' in p.name.lower()), None)
                core_items.append(eggs or peanut_butter)
            
            reasoning_parts.append("Selected oats, fruits, and protein sources for balanced nutrition")
        
        matched_products = [p for p in core_items if p is not None]
    
    elif intent.category == 'groceries':
        reasoning_parts.append("Building complete grocery basket")
        
        # Get variety of categories
        categories_needed = ['staples', 'vegetables', 'pulses', 'cooking']
        for cat in categories_needed:
            cat_products = [p for p in available_products if p.category == cat]
            if cat_products:
                matched_products.extend(cat_products[:2])  # Take top 2 from each
        
        # Add protein
        if 'vegetarian' not in intent.preferences:
            chicken = next((p for p in available_products if 'chicken' in p.name.lower()), None)
            if chicken:
                matched_products.append(chicken)
        else:
            paneer = next((p for p in available_products if 'paneer' in p.name.lower()), None)
            if paneer:
                matched_products.append(paneer)
        
        reasoning_parts.append("Included staples, vegetables, protein, and essentials")
    
    elif 'diabetic-friendly' in intent.preferences:
        reasoning_parts.append("Creating diabetic-friendly meal plan")
        
        diabetic_products = [p for p in available_products 
                           if 'diabetic-friendly' in p.tags or 'low-gi' in p.tags]
        matched_products = diabetic_products[:7]
        reasoning_parts.append("Selected low-GI grains and sugar-free items")
    
    else:
        # Generic scoring-based matching
        scored_products = []
        for product in available_products:
            score = 0
            for pref in intent.preferences:
                if pref in product.tags:
                    score += 2
            for must in intent.must_have:
                if must in product.tags:
                    score += 5
            
            if score > 0:
                scored_products.append((score, product))
        
        scored_products.sort(reverse=True, key=lambda x: x[0])
        matched_products = [p for _, p in scored_products[:8]]
        reasoning_parts.append("Matched products based on your preferences")
    
    # Budget optimization
    total_price = sum(p.price for p in matched_products)
    
    if intent.budget and total_price > intent.budget:
        matched_products.sort(key=lambda x: x.price)
        optimized = []
        running_total = 0
        
        for product in matched_products:
            if running_total + product.price <= intent.budget:
                optimized.append(product)
                running_total += product.price
        
        matched_products = optimized
        total_price = running_total
        reasoning_parts.append(f"Optimized to fit within ₹{intent.budget} budget")
        budget_status = "within_budget"
    elif intent.budget:
        budget_status = "within_budget"
        reasoning_parts.append(f"Total ₹{total_price:.2f} is within your ₹{intent.budget} budget")
    else:
        budget_status = "no_budget_specified"
    
    if not matched_products:
        matched_products = all_products[:5]
        reasoning_parts = ["Showing general recommendations"]
    
    reasoning = ". ".join(reasoning_parts) + "."
    
    # Convert to dict format
    products_dict = [p.dict() for p in matched_products]
    
    return ProductBundle(
        products=products_dict,
        total_price=total_price,
        reasoning=reasoning,
        budget_status=budget_status
    )

# ==================== ANALYTICS ====================

def log_analytics(event_type: str, event_data: Dict, session_id: str = None):
    """Log analytics event to database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analytics (event_type, event_data, session_id)
            VALUES (?, ?, ?)
        ''', (event_type, json.dumps(event_data), session_id))
        conn.commit()

def save_search_history(session_id: str, query: str, intent: Intent, bundle: ProductBundle):
    """Save search to history"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO search_history (session_id, query, intent, results_count, total_price)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, query, json.dumps(intent.dict()), len(bundle.products), bundle.total_price))
        conn.commit()

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    return {
        "message": "IntentShop API v2.0",
        "status": "running",
        "features": {
            "database": "SQLite",
            "claude_api": USE_CLAUDE_API,
            "analytics": True,
            "dynamic_catalog": True
        }
    }

@app.post("/search")
async def search(query: SearchQuery, background_tasks: BackgroundTasks):
    """Enhanced search with Claude API and analytics"""
    try:
        # Generate session ID if not provided
        session_id = query.session_id or hashlib.md5(
            f"{query.query}{datetime.now().isoformat()}".encode()
        ).hexdigest()[:16]
        
        # Parse intent (use Claude if available)
        if USE_CLAUDE_API:
            intent = await parse_intent_with_claude(query.query)
        else:
            intent = parse_intent_local(query.query)
        
        # Match products
        bundle = match_products(intent)
        
        # Log analytics in background
        background_tasks.add_task(
            log_analytics,
            "search",
            {"query": query.query, "intent": intent.dict(), "results": len(bundle.products)},
            session_id
        )
        background_tasks.add_task(
            save_search_history,
            session_id,
            query.query,
            intent,
            bundle
        )
        
        return {
            "session_id": session_id,
            "intent": intent.dict(),
            "results": {
                "products": bundle.products,
                "total_price": bundle.total_price,
                "reasoning": bundle.reasoning,
                "budget_status": bundle.budget_status,
                "savings": max(0, (intent.budget or bundle.total_price) - bundle.total_price) if intent.budget else 0
            }
        }
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/products")
async def get_products(
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    in_stock: bool = True
):
    """Get products with filters"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM products"
        conditions = []
        params = []
        
        if in_stock:
            conditions.append("stock > 0")
        if category:
            conditions.append("category = ?")
            params.append(category)
        if min_price:
            conditions.append("price >= ?")
            params.append(min_price)
        if max_price:
            conditions.append("price <= ?")
            params.append(max_price)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        products = []
        for row in rows:
            products.append({
                "id": row['id'],
                "name": row['name'],
                "category": row['category'],
                "price": row['price'],
                "stock": row['stock'],
                "tags": json.loads(row['tags']),
                "image_url": row['image_url'],
                "description": row['description']
            })
        
        return {"products": products, "count": len(products)}

@app.get("/analytics/popular")
async def get_popular_queries(limit: int = 10):
    """Get most popular search queries"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT query, COUNT(*) as count
            FROM search_history
            GROUP BY query
            ORDER BY count DESC
            LIMIT ?
        ''', (limit,))
        
        results = [{"query": row['query'], "count": row['count']} 
                  for row in cursor.fetchall()]
        
        return {"popular_queries": results}

@app.get("/analytics/stats")
async def get_stats():
    """Get platform statistics"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Total searches
        cursor.execute("SELECT COUNT(*) FROM search_history")
        total_searches = cursor.fetchone()[0]
        
        # Average basket value
        cursor.execute("SELECT AVG(total_price) FROM search_history")
        avg_basket = cursor.fetchone()[0] or 0
        
        # Total products
        cursor.execute("SELECT COUNT(*) FROM products WHERE stock > 0")
        total_products = cursor.fetchone()[0]
        
        # Categories
        cursor.execute("SELECT DISTINCT category FROM products")
        categories = [row['category'] for row in cursor.fetchall()]
        
        return {
            "total_searches": total_searches,
            "average_basket_value": round(avg_basket, 2),
            "total_products": total_products,
            "categories": categories
        }

@app.put("/products/{product_id}/stock")
async def update_stock(product_id: int, stock: int):
    """Update product stock"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE products 
            SET stock = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (stock, product_id))
        conn.commit()
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Product not found")
        
        return {"message": "Stock updated", "product_id": product_id, "new_stock": stock}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
