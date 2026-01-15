import json
import logging
from datetime import datetime

logger = logging.getLogger("app")

def setup_logging(level: str):
    logging.basicConfig(level=level, format="%(message)s")

def log_json(**fields):
    payload = {
        "ts": datetime.utcnow().isoformat() + "Z",
        **fields
    }
    logger.info(json.dumps(payload))
