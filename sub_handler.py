import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SubHandler:
    def __init__(self, node_map: dict, data_saver):
        self.node_map = node_map
        self.data_saver = data_saver

    def datachange_notification(self, node, val, data):
        try:
            node_id = node.nodeid.to_string()
            meta = self.node_map.get(node_id, {"name": node_id, "desc": ""})
            tag_name = meta["name"]
            desc = meta["desc"]

            ts = data.monitored_item.Value.SourceTimestamp or datetime.utcnow()

            # Adjust arguments if your DataSaver.save() expects a different signature
            self.data_saver.save(tag_name, val, ts, desc)

        except Exception:
            logger.exception("Error in datachange_notification")