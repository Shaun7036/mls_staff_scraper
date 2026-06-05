import pytest
from scrapy.exceptions import DropItem

from mls_scraper.items import StaffItem
from mls_scraper.pipelines import StaffPipeline


def make_item(**overrides):
    item = StaffItem()
    item["team"] = overrides.get("team", "Example FC")
    item["source_url"] = overrides.get("source_url", "https://example.com/staff")
    item["name"] = overrides.get("name", "Jane Doe")
    item["title"] = overrides.get("title", "Director")
    item["bio_url"] = overrides.get("bio_url", "")
    item["profile_search_url"] = overrides.get("profile_search_url", "")
    item["linkedin_search_url"] = overrides.get("linkedin_search_url", "")
    item["bio_text"] = overrides.get("bio_text", "")
    item["executive_flag"] = overrides.get("executive_flag", "Yes")
    item["soccer_background"] = overrides.get("soccer_background", "Other")
    item["department"] = overrides.get("department", "Front Office")
    return item


def test_pipeline_normalizes_text():
    pipeline = StaffPipeline()
    pipeline.open_spider(None)

    item = make_item(name="  Jane \n Doe  ", title=" Director\t ")
    processed = pipeline.process_item(item, None)

    assert processed["name"] == "Jane Doe"
    assert processed["title"] == "Director"


def test_pipeline_drops_duplicates():
    pipeline = StaffPipeline()
    pipeline.open_spider(None)

    item = make_item()
    pipeline.process_item(item, None)

    with pytest.raises(DropItem):
        pipeline.process_item(make_item(), None)


def test_pipeline_drops_items_without_names():
    pipeline = StaffPipeline()
    pipeline.open_spider(None)

    with pytest.raises(DropItem):
        pipeline.process_item(make_item(name=""), None)
