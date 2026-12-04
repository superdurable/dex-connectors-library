// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Article, ArticlePage, ArticleSource, NewsSource, SourcesPage, provider_fields::NewsFields,
};
use chrono::{DateTime, SecondsFormat, Utc};

fn page(body: &[u8]) -> Option<NewsFields> {
    let page: NewsFields = serde_json::from_slice(body).ok()?;
    (page.optional::<String>("status").ok()?? == "ok").then_some(page)
}

pub(super) fn articles(body: &[u8], number: i64, size: i64) -> Option<ArticlePage> {
    let page = page(body)?;
    let total = page.optional::<i64>("totalresults").ok()??;
    let rows = page
        .optional::<Vec<Option<NewsFields>>>("articles")
        .ok()??;
    if total < 0 || rows.len() > size as usize {
        return None;
    }
    let articles = rows
        .into_iter()
        .map(|r| article(r.unwrap_or_default()))
        .collect::<Option<_>>()?;
    let page = number.max(1);
    Some(ArticlePage {
        total_results: total,
        articles,
        page,
        has_more: total > 0 && page <= (total - 1) / size,
    })
}
fn article(row: NewsFields) -> Option<Article> {
    let source = row
        .optional::<NewsFields>("source")
        .ok()?
        .unwrap_or_default();
    let published_at = match row.optional::<String>("publishedat").ok()? {
        Some(text) => {
            if text.as_bytes().get(10) != Some(&b'T') {
                return None;
            }
            let value = DateTime::parse_from_rfc3339(&text.replace(',', "."))
                .ok()?
                .with_timezone(&Utc);
            let canonical = value.to_rfc3339_opts(SecondsFormat::AutoSi, true);
            if canonical.contains('.') {
                format!("{}Z", canonical.trim_end_matches('Z').trim_end_matches('0'))
            } else {
                canonical
            }
        }
        None => "0001-01-01T00:00:00Z".into(),
    };
    Some(Article {
        source: ArticleSource {
            id: source.optional("id").ok()?,
            name: source.optional("name").ok()?.unwrap_or_default(),
        },
        author: row.optional("author").ok()?,
        title: row.optional("title").ok()?.unwrap_or_default(),
        description: row.optional("description").ok()?,
        url: row.optional("url").ok()?.unwrap_or_default(),
        url_to_image: row.optional("urltoimage").ok()?,
        published_at,
        content: row.optional("content").ok()?,
    })
}
pub(super) fn sources(body: &[u8]) -> Option<SourcesPage> {
    let rows = page(body)?
        .optional::<Vec<Option<NewsFields>>>("sources")
        .ok()??;
    let sources = rows
        .into_iter()
        .map(|r| source(r.unwrap_or_default()))
        .collect::<Option<_>>()?;
    Some(SourcesPage { sources })
}
fn source(row: NewsFields) -> Option<NewsSource> {
    Some(NewsSource {
        id: row.optional("id").ok()?.unwrap_or_default(),
        name: row.optional("name").ok()?.unwrap_or_default(),
        description: row.optional("description").ok()?.unwrap_or_default(),
        url: row.optional("url").ok()?.unwrap_or_default(),
        category: row.optional("category").ok()?.unwrap_or_default(),
        language: row.optional("language").ok()?.unwrap_or_default(),
        country: row.optional("country").ok()?.unwrap_or_default(),
    })
}
