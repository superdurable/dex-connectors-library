// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

fn zero(value: &i64) -> bool {
    *value == 0
}

/// ReadFeedInput selects one feed document and, optionally, the validators of a previous read of it.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct ReadFeedInput {
    /// URL is the absolute http or https URL of the feed document, such as https://go.dev/blog/feed.atom. An
    /// http URL is requested over https at the same host; a fragment is ignored.
    pub url: String,
    /// ETag is the etag a previous read of this feed returned. The connector sends it as If-None-Match.
    /// Empty sends no If-None-Match header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the lastModified a previous read of this feed returned, an HTTP date. The connector
    /// sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
    /// Limit bounds the returned items, from 1 through 200, in document order. Zero selects 50.
    #[serde(skip_serializing_if = "zero")]
    pub limit: i64,
    /// MaxSummaryCharacters bounds each item summary in Unicode code points, from 1 through 4000. Zero
    /// selects 500.
    #[serde(skip_serializing_if = "zero")]
    pub max_summary_characters: i64,
}

/// FeedItem is one RSS item, Atom entry, or JSON Feed item.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct FeedItem {
    /// ID is the entry's stable identity: the RSS guid, Atom id, RDF rdf:about, or JSON Feed id; else its
    /// link; else a sha256: digest of its title and dates. An identity longer than 2048 bytes is replaced by
    /// its sha256: digest.
    pub id: String,
    /// Title is the entry title as plain text, at most 500 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// Link is the absolute http or https URL of the entry's page, resolved against xml:base and the feed URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub link: String,
    /// PublishedAt is the entry's publication time in UTC, when the feed states a readable one.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub published_at: Option<String>,
    /// UpdatedAt is the entry's last update time in UTC, when the feed states a readable one.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub updated_at: Option<String>,
    /// Summary is the entry summary, or its content when there is no summary, as plain text within the
    /// requested bound. A cut summary ends with an ellipsis.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub summary: String,
    /// Authors holds up to 20 author names, each at most 200 code points.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub authors: Vec<String>,
    /// Categories holds up to 20 distinct categories or tags, each at most 200 code points.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub categories: Vec<String>,
}

/// Text fields are untrusted provider text with HTML removed; escape them before rendering as HTML.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase", default)]
pub struct Feed {
    /// Format is the syndication format of the document. It is empty for notModified.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub format: Option<String>,
    /// Title is the feed title as plain text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// SiteURL is the absolute URL of the site the feed belongs to, when the feed names one.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub site_url: String,
    /// Description is the feed description or subtitle as plain text, at most 1000 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// UpdatedAt is the feed-level update time in UTC: Atom updated, or RSS lastBuildDate or pubDate.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub updated_at: Option<String>,
    /// FinalURL is the https URL that served the response after redirects. A poller may store it in place
    /// of the requested URL.
    pub final_url: String,
    /// ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    /// when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
    /// FetchedAt is the UTC time the Worker read the response.
    pub fetched_at: String,
    /// Items holds at most the requested limit of entries in document order, which is usually newest first.
    pub items: Vec<FeedItem>,
    /// ItemCount is the number of entries in the whole document.
    pub item_count: i64,
    /// HasMore reports that the document held more entries than Items.
    pub has_more: bool,
}
impl Default for Feed {
    fn default() -> Self {
        Self {
            format: Default::default(),
            title: Default::default(),
            site_url: Default::default(),
            description: Default::default(),
            updated_at: Default::default(),
            final_url: Default::default(),
            etag: Default::default(),
            last_modified: Default::default(),
            fetched_at: "0001-01-01T00:00:00Z".into(),
            items: Default::default(),
            item_count: Default::default(),
            has_more: Default::default(),
        }
    }
}

/// DiscoverFeedsInput selects the HTML page whose advertised feeds are listed.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct DiscoverFeedsInput {
    /// URL is the absolute http or https URL of an HTML page, usually a site's home page or blog index, such
    /// as https://go.dev/blog/. An http URL is requested over https at the same host.
    pub url: String,
}

/// DiscoveredFeed is one link rel=alternate element that names a feed media type.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct DiscoveredFeed {
    /// URL is the absolute feed URL without a fragment, resolved against the page's base element and final
    /// URL. Read it with readFeed.
    pub url: String,
    /// Title is the link element's title attribute, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// MediaType is application/rss+xml, application/atom+xml, or application/feed+json.
    pub media_type: String,
}

/// DiscoveredFeeds lists the feeds one page advertises. Titles are untrusted provider text.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase", default)]
pub struct DiscoveredFeeds {
    /// FinalURL is the https URL that served the page after redirects.
    pub final_url: String,
    /// PageTitle is the page's title element as plain text.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub page_title: String,
    /// Feeds holds up to 20 advertised feeds in page order without duplicates. Empty means the page
    /// advertises none; a sitemap or a known feed path may still exist.
    pub feeds: Vec<DiscoveredFeed>,
    /// IsTruncated reports that the page was longer than maxPageBytes and only its prefix was searched.
    pub is_truncated: bool,
    /// FetchedAt is the UTC time the Worker read the page.
    pub fetched_at: String,
}
impl Default for DiscoveredFeeds {
    fn default() -> Self {
        Self {
            final_url: Default::default(),
            page_title: Default::default(),
            feeds: Default::default(),
            is_truncated: Default::default(),
            fetched_at: "0001-01-01T00:00:00Z".into(),
        }
    }
}

/// ReadSitemapInput selects one sitemap, the entries to keep, and optionally the validators of a previous read.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct ReadSitemapInput {
    /// URL is the absolute http or https URL of the sitemap, such as https://www.example.com/sitemap.xml or a
    /// .xml.gz file. An http URL is requested over https at the same host.
    pub url: String,
    /// PathPrefix keeps only urlset entries whose URL path starts with it, compared case-sensitively, such as
    /// /blog/. It must start with a slash. Empty keeps every path. It does not filter a sitemap index.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub path_prefix: String,
    /// LastModifiedAfter keeps only urlset entries whose lastmod, or Google News publication date when lastmod
    /// is missing, is strictly after it. Entries with neither never match. Nil keeps entries of any date. It
    /// does not filter a sitemap index.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub last_modified_after: Option<String>,
    /// Limit bounds the returned entries or child sitemaps, from 1 through 2000. Zero selects 200.
    #[serde(skip_serializing_if = "zero")]
    pub limit: i64,
    /// ETag is the etag a previous read of this sitemap returned. The connector sends it as If-None-Match.
    /// Empty sends no If-None-Match header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the lastModified a previous read of this sitemap returned, an HTTP date. The connector
    /// sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
}

/// SitemapEntry is one url element of a urlset.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct SitemapEntry {
    /// URL is the absolute http or https page URL from loc.
    pub url: String,
    /// LastModifiedAt is the entry's lastmod in UTC, when present and readable.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub last_modified_at: Option<String>,
    /// NewsTitle is the Google News sitemap title of the article, when present.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub news_title: String,
    /// NewsPublishedAt is the Google News sitemap publication date in UTC, when present and readable.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub news_published_at: Option<String>,
}

/// ChildSitemap is one sitemap element of a sitemap index.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct ChildSitemap {
    /// URL is the absolute http or https URL of the child sitemap from loc.
    pub url: String,
    /// LastModifiedAt is the child's lastmod in UTC, when present and readable.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub last_modified_at: Option<String>,
}

/// Sitemap is one parsed sitemap, or only the refreshed validators when the branch is notModified.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase", default)]
pub struct Sitemap {
    /// Kind is urlset or sitemapIndex. It is empty for notModified.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub kind: Option<String>,
    /// FinalURL is the https URL that served the sitemap after redirects.
    pub final_url: String,
    /// Entries holds, for a urlset, the matching page entries newest first: entries with a date by that date
    /// descending, then undated entries in document order. It is empty for an index.
    pub entries: Vec<SitemapEntry>,
    /// Sitemaps holds, for an index, its child sitemaps ordered the same way. Read each with readSitemap. It
    /// is empty for a urlset.
    pub sitemaps: Vec<ChildSitemap>,
    /// TotalEntryCount is the number of url or sitemap entries with a usable URL in the whole document.
    pub total_entry_count: i64,
    /// MatchedEntryCount is the number of entries that pass pathPrefix and lastModifiedAfter; for an index it
    /// equals TotalEntryCount.
    pub matched_entry_count: i64,
    /// HasMore reports that more entries matched than the limit returned; the newest are kept.
    pub has_more: bool,
    /// ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    /// when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
    /// FetchedAt is the UTC time the Worker read the response.
    pub fetched_at: String,
}
impl Default for Sitemap {
    fn default() -> Self {
        Self {
            kind: Default::default(),
            final_url: Default::default(),
            entries: Default::default(),
            sitemaps: Default::default(),
            total_entry_count: Default::default(),
            matched_entry_count: Default::default(),
            has_more: Default::default(),
            etag: Default::default(),
            last_modified: Default::default(),
            fetched_at: "0001-01-01T00:00:00Z".into(),
        }
    }
}

/// ReadPageMetadataInput selects the article page whose head metadata is read.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct ReadPageMetadataInput {
    /// URL is the absolute http or https URL of one HTML page, such as a post URL from readSitemap. An http
    /// URL is requested over https at the same host.
    pub url: String,
}

/// OpenGraphMetadata holds the Open Graph properties of one page.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct OpenGraphMetadata {
    /// Title is og:title.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// Description is og:description.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// ImageURL is the absolute og:image URL, or og:image:secure_url or og:image:url when og:image is missing.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub image_url: String,
    /// Type is og:type, such as article or website.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub r#type: String,
    /// SiteName is og:site_name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub site_name: String,
}

/// StructuredDataMetadata holds the fields of one JSON-LD node.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct StructuredDataMetadata {
    /// Type is the node's first @type, such as BlogPosting.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub r#type: String,
    /// Headline is the node's headline, or its name when it has no headline.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub headline: String,
    /// DatePublished is the node's datePublished in UTC.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub date_published: Option<String>,
    /// DateModified is the node's dateModified in UTC.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub date_modified: Option<String>,
}

/// text fields are untrusted provider text with HTML removed.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase", default)]
pub struct PageMetadata {
    /// FinalURL is the https URL that served the page after redirects.
    pub final_url: String,
    /// Title is the page's title element as plain text, at most 500 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// Description is the meta name=description content, at most 1000 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// CanonicalURL is the absolute link rel=canonical URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub canonical_url: String,
    /// OpenGraph holds the page's og: properties.
    pub open_graph: OpenGraphMetadata,
    /// ArticlePublishedAt is the article:published_time property in UTC.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub article_published_at: Option<String>,
    /// ArticleModifiedAt is the article:modified_time property in UTC.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub article_modified_at: Option<String>,
    /// StructuredData holds the headline and dates of the page's first JSON-LD article, or of its first
    /// JSON-LD node with a headline or date when it declares no article type.
    pub structured_data: StructuredDataMetadata,
    /// PublishedAt is the best publication time: ArticlePublishedAt, else StructuredData.DatePublished.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub published_at: Option<String>,
    /// ModifiedAt is the best modification time: ArticleModifiedAt, else StructuredData.DateModified, else
    /// the og:updated_time property.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub modified_at: Option<String>,
    /// IsTruncated reports that the page was longer than maxPageBytes and only its prefix was read.
    pub is_truncated: bool,
    /// FetchedAt is the UTC time the Worker read the page.
    pub fetched_at: String,
}
impl Default for PageMetadata {
    fn default() -> Self {
        Self {
            final_url: Default::default(),
            title: Default::default(),
            description: Default::default(),
            canonical_url: Default::default(),
            open_graph: Default::default(),
            article_published_at: Default::default(),
            article_modified_at: Default::default(),
            structured_data: Default::default(),
            published_at: Default::default(),
            modified_at: Default::default(),
            is_truncated: Default::default(),
            fetched_at: "0001-01-01T00:00:00Z".into(),
        }
    }
}

/// ReadPageInput selects one article page and, optionally, the validators of a previous read of it.
#[derive(Clone, Debug, Deserialize, Serialize, Default)]
#[serde(rename_all = "camelCase", default)]
pub struct ReadPageInput {
    /// URL is the absolute http or https URL of one article or blog post page, such as a post URL from
    /// readFeed or readSitemap. An http URL is requested over https at the same host; a fragment is ignored.
    pub url: String,
    /// ETag is the etag a previous read of this page returned. The connector sends it as If-None-Match.
    /// Empty sends no If-None-Match header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the lastModified a previous read of this page returned, an HTTP date. The connector
    /// sends it as If-Modified-Since. Empty sends no If-Modified-Since header.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
    /// MaxTextCharacters bounds Text in Unicode code points, from 1 through 100000. Zero selects 20000.
    #[serde(skip_serializing_if = "zero")]
    pub max_text_characters: i64,
}

/// rendering as HTML.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(rename_all = "camelCase", default)]
pub struct Page {
    /// FinalURL is the https URL that served the page after redirects.
    pub final_url: String,
    /// StatusCode is the HTTP status of the final response: a 2xx status, or 304 for notModified.
    pub status_code: i64,
    /// ContentType is the media type the page was read as: text/html, application/xhtml+xml, or text/plain.
    /// A response without a Content-Type header is read as text/html. It is empty for notModified.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub content_type: String,
    /// Title is the page's title element as plain text, else its og:title, at most 500 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub title: String,
    /// Description is the meta name=description content, else og:description, at most 1000 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub description: String,
    /// SiteName is the og:site_name property, at most 200 code points.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub site_name: String,
    /// CanonicalURL is the absolute link rel=canonical URL.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub canonical_url: String,
    /// PublishedAt is the article:published_time property in UTC, else the JSON-LD article datePublished.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub published_at: Option<String>,
    /// Text is the page's readable text with paragraphs separated by one blank line and a line break inside
    /// a paragraph kept as one newline. HTML text comes from the article element with the most text, else
    /// the main element with the most text, else the whole page, without script, style, noscript, template,
    /// svg, math, iframe, title, nav, header, footer, aside, button, select, and textarea content; other
    /// whitespace runs collapse to one space. A plain-text page is returned with only its surrounding
    /// whitespace trimmed. Text is cut to maxTextCharacters, preferring a word boundary, and a cut text ends
    /// with an ellipsis that counts toward the bound.
    pub text: String,
    /// IsTextTruncated reports that Text was cut to maxTextCharacters.
    pub is_text_truncated: bool,
    /// ETag is the response's ETag header. Pass it as the next read's etag. Empty when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub etag: String,
    /// LastModified is the response's Last-Modified header. Pass it as the next read's lastModified. Empty
    /// when the site sent none.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub last_modified: String,
    /// FetchedAt is the UTC time the Worker read the page.
    pub fetched_at: String,
}
impl Default for Page {
    fn default() -> Self {
        Self {
            final_url: Default::default(),
            status_code: Default::default(),
            content_type: Default::default(),
            title: Default::default(),
            description: Default::default(),
            site_name: Default::default(),
            canonical_url: Default::default(),
            published_at: Default::default(),
            text: Default::default(),
            is_text_truncated: Default::default(),
            etag: Default::default(),
            last_modified: Default::default(),
            fetched_at: "0001-01-01T00:00:00Z".into(),
        }
    }
}
