// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    document::*,
    fetch::{Document, ReadError},
    *,
};
use chrono::{DateTime, FixedOffset};
use url::Url;

fn instant(value: Option<&str>) -> Option<DateTime<FixedOffset>> {
    value.and_then(|v| DateTime::parse_from_rfc3339(v).ok())
}
pub(crate) fn parse(
    doc: &Document,
    input: &ReadSitemapInput,
    limit: usize,
) -> Result<Sitemap, ReadError> {
    let raw = xml_text(doc);
    let tree = xml(&raw)?;
    let root = tree.root_element();
    let index = match root.tag_name().name() {
        "urlset" => false,
        "sitemapindex" => true,
        _ => return Err(ReadError::invalid("Expected a urlset or sitemapindex")),
    };
    let mut sitemap = Sitemap {
        kind: Some(if index { "sitemapIndex" } else { "urlset" }.into()),
        ..Default::default()
    };
    let after = instant(input.last_modified_after.as_deref());
    for (i, node) in children(root, Some("*"), if index { "sitemap" } else { "url" })
        .into_iter()
        .enumerate()
    {
        if i >= 100000 {
            return Err(ReadError::invalid(
                "The sitemap lists more than 100000 entries",
            ));
        }
        let url = link(&doc.url, &field(node, Some("*"), "loc"));
        if url.is_empty() {
            continue;
        }
        sitemap.total_entry_count += 1;
        let modified = date(&field(node, Some("*"), "lastmod"));
        if index {
            sitemap.sitemaps.push(ChildSitemap {
                url,
                last_modified_at: modified,
            });
            continue;
        }
        let namespace = Some("http://www.google.com/schemas/sitemap-news/0.9");
        let news = children(node, namespace, "news").into_iter().next();
        let title = news
            .map(|n| bound(&field(n, namespace, "title"), 500))
            .unwrap_or_default();
        let published = news.and_then(|n| date(&field(n, namespace, "publication_date")));
        if let Some(cutoff) = after
            && instant(modified.as_deref().or(published.as_deref()))
                .is_none_or(|date| date <= cutoff)
        {
            continue;
        }
        let parsed = Url::parse(&url).map_err(|_| ReadError::invalid("Invalid sitemap URL"))?;
        if !percent_encoding::percent_decode_str(parsed.path())
            .decode_utf8_lossy()
            .starts_with(&input.path_prefix)
        {
            continue;
        }
        sitemap.entries.push(SitemapEntry {
            url,
            last_modified_at: modified,
            news_title: title,
            news_published_at: published,
        });
    }
    sitemap.entries.sort_by_cached_key(|v| {
        std::cmp::Reverse(instant(
            v.last_modified_at
                .as_deref()
                .or(v.news_published_at.as_deref()),
        ))
    });
    sitemap
        .sitemaps
        .sort_by_cached_key(|v| std::cmp::Reverse(instant(v.last_modified_at.as_deref())));
    let matched = sitemap.entries.len() + sitemap.sitemaps.len();
    sitemap.matched_entry_count = matched as i64;
    sitemap.has_more = matched > limit;
    sitemap.entries.truncate(limit);
    sitemap.sitemaps.truncate(limit);
    Ok(sitemap)
}
