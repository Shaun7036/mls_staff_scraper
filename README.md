# MLS Staff Scraper

Small Scrapy project for scraping public MLS club staff directory pages into CSV rows.

Note: This project uses conda for environment management, but you can just download the dependencies into your 
personal Python environment if you prefer. See environment.yml for the list of dependencies.

## Setup

```bash
conda env create -f environment.yml
conda activate mls-staff-scraper
```

If you update dependencies later:

```bash
conda env update -f environment.yml --prune
```

## How Teams Are Added

This project now supports a low-code extension path for collaborators.

Most people should only need to:

1. Copy [template.yml](./mls_scraper/team_specs/template.yml) to `mls_scraper/team_specs/<team_id>.yml`
2. Fill in the team name, URLs, and CSS selectors
    - The CSS selectors can be identified by opening the staff directory page in a browser 
    - Right-clicking on the relevant text, and selecting "Inspect". 
    - This will open the developer tools where you can see the HTML structure.
    - Identify the appropriate CSS selectors for names, titles, and departments and copy them over.
3. Test it with:

```bash
scrapy crawl team_from_spec -a spec_name=<team_id> -O output/<team_id>.csv
```

If a site does not fit the built-in parser shapes, then we add a custom Python spider. 
That should be the exception, not the default.

## Built-in Parser Shapes

- `split_text`: for rows like `Name | Title` or `Title: Name`
- `named_card`: for card layouts with a name heading and a separate title line
- `table_with_department_headers`: for tables where section rows define the department
- `plain_table`: for normal name/title tables

## Currently Tested With the Following Teams

- NYCFC
- CF Montreal

These current teams are already defined through YAML specs:

- [nycfc.yml](./mls_scraper/team_specs/nycfc.yml)
- [cf_montreal.yml](./mls_scraper/team_specs/cf_montreal.yml)

The scraper only extracts public staff fields. It does not infer sensitive demographics.

## Run Commands

Built-in team aliases:

```bash
scrapy crawl nycfc -O output/nycfc.csv
scrapy crawl cf_montreal -O output/cf_montreal.csv
```

Generic spec-driven run:

```bash
scrapy crawl team_from_spec -a spec_name=nycfc -O output/nycfc.csv
scrapy crawl team_from_spec -a spec_name=cf_montreal -O output/cf_montreal.csv
```

## Output Fields

- `team`
- `source_url`
- `name`
- `title`
- `bio_url`
- `profile_search_url`
- `linkedin_search_url`
- `bio_text`
- `executive_flag`
- `soccer_background`
- `department`

## Profile Lookup Fields

In addition to the above output files, the scrapper also generates some lookup fields to help with manual 
review and research. These include:
- `bio_url`: official team bio/profile page when the staff directory exposes one
- `profile_search_url`: a generated Google search for `"<name>" "<team>" profile`
- `linkedin_search_url`: a generated Google search for `site:linkedin.com/in "<name>" "<team>"`

These lookup fields are only meant to help the user navigate to public profiles manually. The scraper does not attempt 
to access any of these lookup URLs or extract any additional information from them but it will save you a lot of time. 
