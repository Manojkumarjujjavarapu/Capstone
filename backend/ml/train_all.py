import asyncio
import logging
from ml.pipelines.retrain_pipeline import run_retraining

logger = logging.getLogger("shopnex.ml.train")

async def train_models():
    """
    Wrapper for the new auto-retraining pipeline to maintain backward compatibility
    with existing system bootstrap calls.
    """
    logger.info("Starting ML model training pipeline...")
    await run_retraining()
    return True

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    asyncio.run(train_models())
