BOT_NAME = "mls_scraper"
USER_AGENT = "mls-staff-scraper/0.1 (+public research project)"

SPIDER_MODULES = ["mls_scraper.spiders"]
NEWSPIDER_MODULE = "mls_scraper.spiders"

ROBOTSTXT_OBEY = True
TELNETCONSOLE_ENABLED = False

CONCURRENT_REQUESTS = 8
DOWNLOAD_TIMEOUT = 20
RETRY_ENABLED = True
RETRY_TIMES = 2
LOG_LEVEL = "INFO"

ITEM_PIPELINES = {
    "mls_scraper.pipelines.StaffPipeline": 300,
}

FEED_EXPORT_ENCODING = "utf-8"
FEED_EXPORT_FIELDS = [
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
]

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
