import logging
from database import get_database

logger = logging.getLogger("shopnex.ml.patch")

def patch_ml_agent():
    try:
        from agents import ml_expert_agent
        from ml.utils.data_augmentor import auto_augment
        
        # Save the original get_historical_data function
        original_get_data = ml_expert_agent.get_historical_data

        async def patched_get_data(product_id: str):
            try:
                # 1. Fetch real data using original function
                real_df = await original_get_data(product_id)
                
                # 2. Fetch product details from MongoDB to inform synthetic generator
                db = get_database()
                # Handle both ObjectId formats and generic baselines safely
                from bson.objectid import ObjectId
                query = {"_id": ObjectId(product_id)} if len(product_id) == 24 else {"name": product_id}
                
                try:
                    product = await db.products.find_one(query)
                except:
                    product = None
                    
                products_list = [product] if product else [{"_id": product_id, "price": 100}]
                
                # 3. Transparently augment the dataframe if insufficient
                final_df = auto_augment(real_df, products_list)
                
                return final_df
                
            except Exception as e:
                logger.error(f"Auto ML Patch failed safely, falling back to original: {e}")
                return await original_get_data(product_id)

        # 4. Inject the patched function directly into the module's namespace
        ml_expert_agent.get_historical_data = patched_get_data
        logger.info("✅ ML Expert Agent successfully patched with Auto-Augment capabilities.")
        
    except Exception as e:
        logger.error(f"Failed to apply auto_ml_patch: {e}")
