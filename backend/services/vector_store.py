"""
Vector Store Service - Syncs MongoDB products to ChromaDB for RAG retrieval
"""
from services.ai_config import get_product_collection
from database import get_database

async def sync_products_to_vectorstore():
    """Sync all products from MongoDB to ChromaDB"""
    db = get_database()
    collection = get_product_collection()
    
    # Clear existing products
    existing = collection.count()
    if existing > 0:
        all_ids = collection.get()["ids"]
        if all_ids:
            collection.delete(ids=all_ids)
    
    # Fetch all products from MongoDB
    products = await db.products.find({}).to_list(length=10000)
    
    if not products:
        print("⚠️ No products to sync to vector store")
        return
    
    documents = []
    metadatas = []
    ids = []
    
    for product in products:
        # Create searchable text document
        specs = product.get("specifications", {})
        specs_text = ", ".join([f"{k}: {v}" for k, v in specs.items()]) if specs else ""
        tags = ", ".join(product.get("tags", []))
        
        reviews = product.get("reviews", [])
        avg_rating = 0
        if reviews:
            avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
        
        doc_text = (
            f"Product: {product['title']}. "
            f"Brand: {product.get('brand', 'N/A')}. "
            f"Category: {product['category']}, {product.get('subcategory', '')}. "
            f"Price: ${product['price']}. "
            f"Description: {product['description']} "
            f"Specifications: {specs_text}. "
            f"Tags: {tags}. "
            f"Rating: {round(avg_rating, 1)}/5 ({len(reviews)} reviews). "
            f"Stock: {product['stock']} available."
        )
        
        documents.append(doc_text)
        metadatas.append({
            "product_id": str(product["_id"]),
            "title": product["title"],
            "brand": product.get("brand", ""),
            "category": product["category"],
            "subcategory": product.get("subcategory", ""),
            "price": float(product["price"]),
            "stock": int(product["stock"]),
            "image": product.get("images", [""])[0] if product.get("images") else "",
            "avg_rating": round(avg_rating, 1)
        })
        ids.append(str(product["_id"]))
    
    # Add to ChromaDB
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✅ Synced {len(documents)} products to ChromaDB vector store")

def search_products(query: str, n_results: int = 5, filters: dict = None):
    """Search products using semantic search"""
    collection = get_product_collection()
    
    where_filter = None
    if filters:
        conditions = []
        if "category" in filters:
            conditions.append({"category": {"$eq": filters["category"]}})
        if "min_price" in filters:
            conditions.append({"price": {"$gte": filters["min_price"]}})
        if "max_price" in filters:
            conditions.append({"price": {"$lte": filters["max_price"]}})
        if "brand" in filters:
            conditions.append({"brand": {"$eq": filters["brand"]}})
        
        if len(conditions) == 1:
            where_filter = conditions[0]
        elif len(conditions) > 1:
            where_filter = {"$and": conditions}
    
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()) if collection.count() > 0 else 1,
        where=where_filter if where_filter and collection.count() > 0 else None
    )
    
    products = []
    if results and results["documents"] and results["documents"][0]:
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results["metadatas"] else {}
            distance = results["distances"][0][i] if results["distances"] else 0
            relevance_score = 1 - (distance / 2)  # Normalize distance to similarity
            
            # Strict RAG Similarity Threshold: Only keep high-quality semantic matches
            if relevance_score < 0.3:
                continue
                
            products.append({
                "document": doc,
                "metadata": meta,
                "relevance_score": relevance_score
            })
    
    return products

def search_knowledge(query: str, n_results: int = 3):
    """Search company knowledge base"""
    from services.ai_config import get_knowledge_collection
    collection = get_knowledge_collection()
    
    if collection.count() == 0:
        return []
    
    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count())
    )
    
    docs = []
    if results and results["documents"] and results["documents"][0]:
        for doc in results["documents"][0]:
            docs.append(doc)
    
    return docs
