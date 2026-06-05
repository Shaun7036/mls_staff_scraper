from scrapy.exceptions import DropItem

from mls_scraper.items import STAFF_ITEM_FIELDS
from mls_scraper.utils.normalize import normalize_text


class StaffPipeline:
    """Normalize and deduplicate staff rows before export."""

    def open_spider(self, spider=None):
        del spider
        self.seen_keys = set()

    def process_item(self, item, spider=None):
        del spider

        for field in STAFF_ITEM_FIELDS:
            item[field] = normalize_text(item.get(field, ""))

        if not item.get("name"):
            raise DropItem("Dropping item without a staff name.")

        dedupe_key = (
            item.get("team", ""),
            item.get("name", ""),
            item.get("title", ""),
        )
        if dedupe_key in self.seen_keys:
            raise DropItem(f"Duplicate item: {dedupe_key}")

        self.seen_keys.add(dedupe_key)
        return item
