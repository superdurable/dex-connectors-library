// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

fn is_zero(value: &i64) -> bool {
    *value == 0
}

/// SearchArticlesInput selects one page of NewsAPI's everything search.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SearchArticlesInput {
    /// Query is NewsAPI's keyword expression, up to 500 characters. It supports quoted phrases, + and - prefixes, AND, OR, NOT, and parentheses. The connector form-encodes it.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub query: String,
    /// SearchIn limits Query matching to title, description, or content. Empty searches all three.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub search_in: Vec<String>,
    /// Sources lists up to 20 NewsAPI source IDs, such as bbc-news.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub sources: Vec<String>,
    /// Domains restricts results to these domains, such as techcrunch.com.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub domains: Vec<String>,
    /// ExcludeDomains removes results from these domains.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub exclude_domains: Vec<String>,
    /// From is the oldest publication time, as a date such as 2026-01-05, a UTC time such as 2026-01-05T07:00:00, or an RFC 3339 time. Empty uses the oldest article the plan allows.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub from: String,
    /// To is the newest publication time in the same forms. Empty means now.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub to: String,
    /// Language is one of Languages. Empty returns articles in every language.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub language: String,
    /// SortBy is publishedAt (newest first), relevancy, or popularity. Empty uses NewsAPI's default, publishedAt.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub sort_by: String,
    /// PageSize is the number of articles per page, from 1 through 100. Zero uses NewsAPI's default of 100.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is the 1-based page number. Zero selects page 1.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
}

/// GetTopHeadlinesInput filters one page of breaking headlines.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct GetTopHeadlinesInput {
    /// Country is a two-letter ISO 3166-1 code; it cannot be combined with Sources.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub country: String,
    /// Category is one of HeadlineCategories; it cannot be combined with Sources.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub category: String,
    /// Sources lists provider source IDs; it cannot be combined with Country or Category.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub sources: Vec<String>,
    /// Query is a keyword or phrase; blank uses the selected country, category, or sources.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub query: String,
    /// PageSize is 1 to 100; zero uses NewsAPI's default of 20.
    #[serde(skip_serializing_if = "is_zero")]
    pub page_size: i64,
    /// Page is 1-based; zero selects the first page.
    #[serde(skip_serializing_if = "is_zero")]
    pub page: i64,
}

/// ListSourcesInput filters NewsAPI publishers. blank fields return all sources.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct ListSourcesInput {
    /// Category is one of HeadlineCategories; blank includes every category.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub category: String,
    /// Language is a two-letter code from Languages; blank includes every language.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub language: String,
    /// Country is a lowercase two-letter ISO 3166-1 code; blank includes every country.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub country: String,
}

/// ArticleSource names an article's publisher.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct ArticleSource {
    /// ID is NewsAPI's source ID, such as bbc-news, or nil for a publisher without one.
    pub id: Option<String>,
    /// Name is the publisher's display name.
    pub name: String,
}

/// Article preserves NewsAPI's article fields. A pointer field is nil when NewsAPI sends null, so an
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct Article {
    /// Source identifies the publisher.
    pub source: ArticleSource,
    /// Author is the byline, or nil when NewsAPI has none.
    pub author: Option<String>,
    /// Title is the headline.
    pub title: String,
    /// Description is the article summary, or nil when NewsAPI has none.
    pub description: Option<String>,
    /// URL links to the article on the publisher's site.
    pub url: String,
    /// URLToImage links to the article's lead image, or is nil.
    pub url_to_image: Option<String>,
    /// PublishedAt is the publication time in UTC.
    pub published_at: String,
    /// Content is NewsAPI's excerpt of the body, truncated by NewsAPI to about 200 characters, or nil.
    pub content: Option<String>,
}

/// ArticlePage is one page of matching articles in NewsAPI's order.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct ArticlePage {
    /// TotalResults is NewsAPI's count of all matching articles. The Developer plan returns only the first 100.
    pub total_results: i64,
    /// Articles holds this page, possibly empty.
    pub articles: Vec<Article>,
    /// Page is the 1-based page this result holds.
    pub page: i64,
    /// HasMore reports that TotalResults exceeds the articles up to and including this page.
    pub has_more: bool,
}

/// NewsSource is one NewsAPI publisher.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct NewsSource {
    /// ID is the source ID accepted by headline and article queries.
    pub id: String,
    /// Name is the publisher's display name.
    pub name: String,
    /// Description is the publisher's summary.
    pub description: String,
    /// URL is the publisher's home page.
    pub url: String,
    /// Category describes the publisher's news topic.
    pub category: String,
    /// Language is its publication language code.
    pub language: String,
    /// Country is its country code.
    pub country: String,
}

/// SourcesPage contains the available NewsAPI publishers.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SourcesPage {
    /// Sources contains the matching publishers, possibly empty.
    pub sources: Vec<NewsSource>,
}
