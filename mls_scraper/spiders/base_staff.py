from typing import Any, Dict, Iterable, Mapping, Sequence

from scrapy import Request, Spider
from scrapy.http import Response
from scrapy.selector import Selector

from mls_scraper.items import STAFF_ITEM_FIELDS, StaffItem
from mls_scraper.utils.classify import classify_executive, classify_soccer_background
from mls_scraper.utils.links import build_linkedin_search_url, build_profile_search_url
from mls_scraper.utils.normalize import join_clean_text, normalize_text


class BaseStaffSpider(Spider):
    """
    Shared crawler workflow for public staff directory pages.

    Subclasses only need to define:
    - team_name
    - directory_pages
    - extract_staff_rows(response)

    Each extracted row should be a dict-like object that may include:
    team, source_url, name, title, bio_url, bio_text, department
    """

    team_name = ""
    directory_pages: Sequence[Mapping[str, Any]] = ()
    bio_text_selector = "main ::text"

    async def start(self):
        for request in self.start_requests():
            yield request

    def start_requests(self) -> Iterable[Request]:
        if not self.team_name:
            raise NotImplementedError("Subclasses must define team_name.")

        if not self.directory_pages:
            raise NotImplementedError("Subclasses must define directory_pages.")

        for page in self.directory_pages:
            url = page["url"]
            meta = {
                "default_department": normalize_text(page.get("department", "")),
                "page_config": page,
            }
            yield Request(url=url, callback=self.parse_listing, meta=meta)

    def parse_listing(self, response: Response):
        default_department = response.meta.get("default_department", "")

        for row in self.extract_staff_rows(response):
            yield from self.process_staff_row(
                response=response,
                row=row,
                default_department=default_department,
            )

    def extract_staff_rows(self, response: Response) -> Iterable[Mapping[str, str]]:
        raise NotImplementedError("Subclasses must implement extract_staff_rows().")

    def process_staff_row(
        self,
        response: Response,
        row: Mapping[str, str],
        default_department: str = "",
    ):
        item_data = self.build_item_data(
            response=response,
            row=row,
            default_department=default_department,
        )

        bio_url = item_data.get("bio_url", "")
        if bio_url:
            yield response.follow(
                bio_url,
                callback=self.parse_bio,
                cb_kwargs={"item_data": item_data},
            )
            return

        yield self.finalize_item(item_data)

    def parse_bio(self, response: Response, item_data: Dict[str, str]):
        item_data["bio_text"] = self.extract_bio_text(response, item_data)
        item_data["bio_url"] = item_data.get("bio_url") or response.url
        yield self.finalize_item(item_data)

    def extract_bio_text(self, response: Response, item_data: Mapping[str, str]) -> str:
        del item_data

        if not self.bio_text_selector:
            return ""

        return join_clean_text(response.css(self.bio_text_selector).getall())

    def build_item_data(
        self,
        response: Response,
        row: Mapping[str, str],
        default_department: str = "",
    ) -> Dict[str, str]:
        item_data = {field: "" for field in STAFF_ITEM_FIELDS}

        for field in STAFF_ITEM_FIELDS:
            item_data[field] = normalize_text(row.get(field, ""))

        item_data["team"] = item_data["team"] or self.team_name
        item_data["source_url"] = item_data["source_url"] or response.url
        item_data["department"] = item_data["department"] or default_department

        bio_url = row.get("bio_url", "")
        item_data["bio_url"] = response.urljoin(bio_url) if bio_url else ""

        return item_data

    def finalize_item(self, item_data: Mapping[str, str]) -> StaffItem:
        item = StaffItem()

        normalized = {
            field: normalize_text(item_data.get(field, ""))
            for field in STAFF_ITEM_FIELDS
        }
        normalized["team"] = normalized["team"] or self.team_name
        normalized["profile_search_url"] = build_profile_search_url(
            normalized.get("name", ""),
            normalized.get("team", ""),
        )
        normalized["linkedin_search_url"] = build_linkedin_search_url(
            normalized.get("name", ""),
            normalized.get("team", ""),
        )
        normalized["executive_flag"] = classify_executive(normalized.get("title", ""))
        normalized["soccer_background"] = classify_soccer_background(
            normalized.get("bio_text", "")
        )

        for field in STAFF_ITEM_FIELDS:
            item[field] = normalized.get(field, "")

        return item

    @staticmethod
    def text(node: Selector, selector: str) -> str:
        return normalize_text(node.css(selector).get(default=""))

    @staticmethod
    def text_list(node: Selector, selector: str) -> str:
        return join_clean_text(node.css(selector).getall())

    @staticmethod
    def href(node: Selector, selector: str) -> str:
        return normalize_text(node.css(selector).get(default=""))
