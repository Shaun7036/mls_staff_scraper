from typing import Any, Iterable, Mapping

from scrapy.http import Response

from mls_scraper.specs import load_team_spec
from mls_scraper.spiders.base_staff import BaseStaffSpider
from mls_scraper.utils.normalize import normalize_text


class ConfigurableStaffSpider(BaseStaffSpider):
    """
    Low-code spider driven by a YAML team spec.

    Most collaborators should only need to create or edit a file in
    mls_scraper/team_specs/ and run this spider with a spec name.
    """

    spec_name = ""

    def __init__(self, *args, **kwargs):
        runtime_spec_name = kwargs.pop("spec_name", "") or kwargs.pop("spec", "")
        super().__init__(*args, **kwargs)

        resolved_spec_name = runtime_spec_name or self.spec_name
        spec = load_team_spec(resolved_spec_name)

        self.spec_name = resolved_spec_name
        self.team_name = spec["team_name"]
        self.bio_text_selector = spec.get("bio_text_selector", self.bio_text_selector)
        self.directory_pages = tuple(spec["pages"])

    def extract_staff_rows(self, response: Response) -> Iterable[Mapping[str, str]]:
        page_config = response.meta.get("page_config", {})
        parsers = page_config.get("parsers", [])

        for parser in parsers:
            kind = parser.get("kind", "")
            if kind == "split_text":
                yield from self.parse_split_text(response, parser)
            elif kind == "named_card":
                yield from self.parse_named_card(response, parser)
            elif kind == "table_with_department_headers":
                yield from self.parse_table_with_department_headers(response, parser)
            elif kind == "plain_table":
                yield from self.parse_plain_table(response, parser)
            else:
                raise ValueError(f"Unsupported parser kind: {kind}")

    def parse_split_text(
        self,
        response: Response,
        parser: Mapping[str, Any],
    ) -> Iterable[Mapping[str, str]]:
        item_selector = parser["item_selector"]
        text_selector = parser.get("text_selector", "::text")
        split_on = parser["split_on"]
        field_order = parser.get("field_order", "name_title")
        title_required = bool(parser.get("title_required", False))
        department = normalize_text(parser.get("department", ""))
        bio_url_selector = parser.get("bio_url_selector", "")

        for node in response.css(item_selector):
            raw_text = self.text_list(node, text_selector)
            first, second = self.split_once(raw_text, split_on)

            if field_order == "title_name":
                title, name = first, second
            else:
                name, title = first, second

            if not name:
                continue

            if title_required and not title:
                continue

            row = {
                "name": name,
                "title": title,
                "department": department,
            }
            if bio_url_selector:
                row["bio_url"] = self.href(node, bio_url_selector)

            yield row

    def parse_named_card(
        self,
        response: Response,
        parser: Mapping[str, Any],
    ) -> Iterable[Mapping[str, str]]:
        item_selector = parser["item_selector"]
        name_selector = parser["name_selector"]
        title_selector = parser.get("title_selector", "")
        title_split_on = parser.get("title_split_on", "")
        title_keep = parser.get("title_keep", "before")
        title_required = bool(parser.get("title_required", False))
        department = normalize_text(parser.get("department", ""))
        bio_url_selector = parser.get("bio_url_selector", "")

        for node in response.css(item_selector):
            name = self.text(node, name_selector)
            title_text = self.text_list(node, title_selector) if title_selector else ""
            title = title_text

            if title_split_on:
                title = self.take_split_side(title_text, title_split_on, title_keep)

            if not name:
                continue

            if title_required and not title:
                continue

            row = {
                "name": name,
                "title": title,
                "department": department,
            }
            if bio_url_selector:
                row["bio_url"] = self.href(node, bio_url_selector)

            yield row

    def parse_table_with_department_headers(
        self,
        response: Response,
        parser: Mapping[str, Any],
    ) -> Iterable[Mapping[str, str]]:
        table = self.select_table(response, parser)
        if table is None:
            return

        name_selector = parser["name_selector"]
        title_selector = parser["title_selector"]
        department = normalize_text(parser.get("department", ""))
        header_transform = parser.get("header_transform", "")
        row_selector = parser.get("row_selector", "tr")
        current_department = department

        for row in table.css(row_selector):
            name = self.text_list(row, name_selector)
            title = self.text_list(row, title_selector)

            if not name:
                continue

            if not title:
                current_department = self.transform_department(name, header_transform)
                continue

            yield {
                "name": name,
                "title": title,
                "department": current_department or department,
            }

    def parse_plain_table(
        self,
        response: Response,
        parser: Mapping[str, Any],
    ) -> Iterable[Mapping[str, str]]:
        table = self.select_table(response, parser)
        if table is None:
            return

        name_selector = parser["name_selector"]
        title_selector = parser["title_selector"]
        department = normalize_text(parser.get("department", ""))
        row_selector = parser.get("row_selector", "tr")
        title_required = bool(parser.get("title_required", True))

        for row in table.css(row_selector):
            name = self.text_list(row, name_selector)
            title = self.text_list(row, title_selector)

            if not name:
                continue

            if title_required and not title:
                continue

            yield {
                "name": name,
                "title": title,
                "department": department,
            }

    @staticmethod
    def split_once(value: str, delimiter: str) -> tuple[str, str]:
        normalized = normalize_text(value)
        if not normalized or delimiter not in normalized:
            return normalized, ""

        first, second = normalized.split(delimiter, 1)
        return normalize_text(first), normalize_text(second)

    @staticmethod
    def take_split_side(value: str, delimiter: str, keep: str) -> str:
        normalized = normalize_text(value)
        if not normalized or delimiter not in normalized:
            return ""

        first, second = normalized.split(delimiter, 1)
        if keep == "after":
            return normalize_text(second)

        return normalize_text(first)

    @staticmethod
    def transform_department(value: str, transform_name: str) -> str:
        normalized = normalize_text(value)
        if transform_name == "title":
            return normalized.title()

        if transform_name == "upper":
            return normalized.upper()

        return normalized

    @staticmethod
    def select_table(response: Response, parser: Mapping[str, Any]):
        tables = response.css(parser["table_selector"])
        table_index = int(parser.get("table_index", 0))
        if len(tables) <= table_index:
            return None

        return tables[table_index]


class TeamFromSpecSpider(ConfigurableStaffSpider):
    name = "team_from_spec"
