import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SubHandler:
    def __init__(self, tag_map: dict, data_saver):
        """
        tag_map: dict mapping NodeId string -> friendly tag name
        e.g. {"ns=6;s=::pgTrendDat:TrendDataDisTemp1": "Temp1"}
        """
        self.tag_map = tag_map
        self.data_saver = data_saver

    def datachange_notification(self, node, val, data):
        try:
            # Local attribute only — does NOT make an OPC-UA network call
            node_id = node.nodeid.to_string()
            tag_name = self.tag_map.get(node_id, node_id)

            ts = data.monitored_item.Value.SourceTimestamp or datetime.utcnow()

            # Keep handler fast; save/queue the value directly
            self.data_saver.save(tag_name, val, ts)

        except Exception:
            # Prints exception type + full traceback even if str(e) is ""
            logger.exception("Error in datachange_notification")