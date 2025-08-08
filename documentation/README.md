# Documentation Collection

This folder contains all documentation crawled using Firecrawl, organized by crawl sessions.

## Improved Folder Structure

```
documentation/
├── crawls/                    # All crawl sessions
│   ├── docs.firecrawl.dev_20250808_122620/  # Individual crawl folder
│   │   ├── metadata.json     # Crawl information
│   │   ├── pages/            # All scraped pages
│   │   │   ├── page_001.md
│   │   │   ├── page_002.md
│   │   │   └── ...
│   │   └── raw/              # Raw data for this crawl
│   │       └── response.json
│   └── example.com_20250808_130000/  # Another crawl session
└── index.json               # Index of all crawls
```

## Benefits of New Structure

- **Easy navigation**: Each crawl in its own folder
- **Self-contained**: All data for a crawl stays together
- **Timestamped**: Easy to find recent crawls
- **Metadata**: Each crawl includes source URL, date, page count
- **Searchable**: Index file for finding crawls

## Usage

Use the scripts in the parent directory to crawl documentation sites. Each crawl will automatically create its own organized folder.