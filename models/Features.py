import logging
from typing import List
import db
from enum import Enum

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class FeatureEnum(Enum):
    DUMMY_FEATURE = -1
    REQUEST_CATEGORIES = 1

async def get_features_from_db(server_id: int) -> List[FeatureEnum]:
    logger.debug("[%d] loading server features", server_id)
    l = await db.get_server_features(server_id)

    ret: List[FeatureEnum] = []

    for f in l:
        try:
            ret.append(FeatureEnum(f))
        except ValueError:
            pass
    return ret

