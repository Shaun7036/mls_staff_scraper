from scrapy import Field, Item

STAFF_ITEM_FIELDS = (
    "team",
    "source_url",
    "name",
    "title",
    "bio_url",
    "profile_search_url",
    "linkedin_search_url",
    "bio_text",
    "executive_flag",
    "soccer_background",
    "department",
)


class StaffItem(Item):
    """Canonical row exported for each public staff member."""

    team = Field()
    source_url = Field()
    name = Field()
    title = Field()
    bio_url = Field()
    profile_search_url = Field()
    linkedin_search_url = Field()
    bio_text = Field()
    executive_flag = Field()
    soccer_background = Field()
    department = Field()
