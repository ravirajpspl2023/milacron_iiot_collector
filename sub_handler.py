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

            # Prefer OPC-UA SourceTimestamp; fall back to ServerTimestamp, then UTC now
            ts = None
            try:
                value_obj = data.monitored_item.Value
                ts = getattr(value_obj, "SourceTimestamp", None) or getattr(
                    value_obj, "ServerTimestamp", None
                )
            except Exception:
                ts = None

            if ts is None:
                ts = datetime.utcnow()

            # DataSaver.save() expects a single dict
            payload = {
                "tag": tag_name,
                "value": val,
                "timestamp": ts.isoformat() if hasattr(ts, "isoformat") else str(ts),
                "description": desc,
            }
            self.data_saver.save(payload)

        except Exception:
            logger.exception("Error in datachange_notification")
