// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{document::*, fetch::Document, *};
use ego_tree::iter::Edge;
use scraper::{ElementRef, Html, Node};
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use url::Url;

fn block(tag: &str) -> bool {
    matches!(
        tag,
        "address"
            | "article"
            | "aside"
            | "blockquote"
            | "dd"
            | "details"
            | "div"
            | "dl"
            | "dt"
            | "figcaption"
            | "figure"
            | "footer"
            | "h1"
            | "h2"
            | "h3"
            | "h4"
            | "h5"
            | "h6"
            | "header"
            | "hr"
            | "img"
            | "li"
            | "main"
            | "nav"
            | "ol"
            | "p"
            | "pre"
            | "section"
            | "summary"
            | "table"
            | "td"
            | "th"
            | "tr"
            | "ul"
    )
}
fn skip(tag: &str) -> bool {
    matches!(tag, "script" | "style" | "noscript" | "template" | "svg")
}
fn boilerplate(tag: &str) -> bool {
    skip(tag)
        || matches!(
            tag,
            "math"
                | "iframe"
                | "title"
                | "nav"
                | "header"
                | "footer"
                | "aside"
                | "button"
                | "select"
                | "textarea"
        )
}
pub(crate) fn fragment(raw: &str) -> String {
    if !raw.contains(['<', '&']) {
        return space(raw);
    }
    let doc = Html::parse_fragment(raw);
    let mut text = String::new();
    let mut skipped = 0;
    for event in doc.tree.root().traverse() {
        let (node, open) = match event {
            Edge::Open(n) => (n, true),
            Edge::Close(n) => (n, false),
        };
        match node.value() {
            Node::Element(e) if skip(e.name()) => {
                if open {
                    skipped += 1;
                } else {
                    skipped -= 1;
                }
            }
            Node::Element(e) if block(e.name()) || e.name() == "br" => text.push(' '),
            Node::Text(t) if open && skipped == 0 => text.push_str(t),
            _ => {}
        }
    }
    space(&text)
}
#[derive(Default)]
struct Region {
    depth: usize,
    values: Vec<Vec<String>>,
}
impl Region {
    fn transition(&mut self, open: bool) {
        if open {
            if self.depth == 0 {
                self.values.push(Vec::new());
            }
            self.depth += 1;
        } else {
            self.depth -= 1;
        }
    }
    fn add(&mut self, value: &str) {
        if self.depth > 0
            && let Some(last) = self.values.last_mut()
        {
            last.push(value.into());
        }
    }
    fn largest(self) -> String {
        self.values
            .into_iter()
            .map(|p| p.join("\n\n"))
            .fold(String::new(), |longest, text| {
                if text.len() > longest.len() {
                    text
                } else {
                    longest
                }
            })
    }
}
#[derive(Default)]
struct Readable {
    body: Vec<String>,
    articles: Region,
    mains: Region,
    line: String,
    lines: Vec<String>,
}
impl Readable {
    fn newline(&mut self) {
        let line = space(&self.line);
        self.line.clear();
        if !line.is_empty() {
            self.lines.push(line);
        }
    }
    fn paragraph(&mut self) {
        self.newline();
        if self.lines.is_empty() {
            return;
        }
        let paragraph = self.lines.join("\n");
        self.lines.clear();
        self.articles.add(&paragraph);
        self.mains.add(&paragraph);
        self.body.push(paragraph);
    }
    fn collect(mut self, tree: &Html) -> String {
        let mut skipped = 0;
        for event in tree.tree.root().traverse() {
            let (node, open) = match event {
                Edge::Open(n) => (n, true),
                Edge::Close(n) => (n, false),
            };
            match node.value() {
                Node::Text(text) if open && skipped == 0 => self.line.push_str(text),
                Node::Element(e) if boilerplate(e.name()) => {
                    if open {
                        if skipped == 0 {
                            self.paragraph();
                        }
                        skipped += 1;
                    } else {
                        skipped -= 1;
                    }
                }
                Node::Element(e) if skipped == 0 => {
                    let tag = e.name();
                    if tag == "br" {
                        self.newline();
                    }
                    if block(tag) {
                        self.paragraph();
                    }
                    if tag == "article" {
                        self.articles.transition(open);
                    } else if tag == "main" {
                        self.mains.transition(open);
                    }
                }
                _ => {}
            }
        }
        self.paragraph();
        for region in [self.articles, self.mains] {
            let result = region.largest();
            if !result.is_empty() {
                return result;
            }
        }
        self.body.join("\n\n")
    }
}
fn html_document(doc: &Document) -> Html {
    let mut charset = doc.charset.clone();
    if charset.is_empty() {
        let prefix = String::from_utf8_lossy(&doc.bytes[..doc.bytes.len().min(1024)]);
        let header = Html::parse_document(&prefix);
        for node in header
            .tree
            .root()
            .descendants()
            .filter_map(ElementRef::wrap)
            .filter(|n| n.value().name() == "meta")
        {
            if let Some(label) = node.attr("charset") {
                charset = label.into();
                break;
            }
            if node
                .attr("http-equiv")
                .is_some_and(|v| v.eq_ignore_ascii_case("content-type"))
                && let Some((_, v)) = node
                    .attr("content")
                    .unwrap_or("")
                    .to_ascii_lowercase()
                    .split_once("charset=")
            {
                charset = v.trim_matches([' ', '"', '\'']).into();
                break;
            }
        }
        if charset.is_empty() && std::str::from_utf8(&doc.bytes).is_err() {
            charset = "windows-1252".into();
        }
    }
    Html::parse_document(&decode(&doc.bytes, &charset))
}
struct Head<'a> {
    title: String,
    base: Url,
    links: Vec<ElementRef<'a>>,
    meta: HashMap<String, String>,
    scripts: Vec<String>,
}
impl<'a> Head<'a> {
    fn scan(tree: &'a Html, url: &Url) -> Self {
        let mut head = Self {
            title: String::new(),
            base: url.clone(),
            links: Vec::new(),
            meta: HashMap::new(),
            scripts: Vec::new(),
        };
        let mut base = String::new();
        for node in tree.tree.root().descendants().filter_map(ElementRef::wrap) {
            match node.value().name() {
                "title"
                    if head.title.is_empty()
                        && !node
                            .ancestors()
                            .filter_map(ElementRef::wrap)
                            .any(|p| matches!(p.value().name(), "svg" | "math")) =>
                {
                    head.title = bound(&node.text().collect::<String>(), 500)
                }
                "base" if base.is_empty() => base = node.attr("href").unwrap_or("").into(),
                "link" if head.links.len() < 200 => head.links.push(node),
                "meta" if head.meta.len() < 400 => {
                    if let Some(content) = node.attr("content").filter(|v| !v.trim().is_empty()) {
                        for key in ["name", "property"] {
                            if let Some(name) = node.attr(key) {
                                head.meta
                                    .entry(name.trim().to_ascii_lowercase())
                                    .or_insert_with(|| content.trim().into());
                            }
                        }
                    }
                }
                "script"
                    if head.scripts.len() < 20
                        && node
                            .attr("type")
                            .is_some_and(|v| v.eq_ignore_ascii_case("application/ld+json")) =>
                {
                    let script = node.text().collect::<String>();
                    if script.len() <= 262144 {
                        head.scripts.push(script);
                    }
                }
                _ => {}
            }
        }
        if let Ok(resolved) = Url::parse(&link(url, &base)) {
            head.base = resolved;
        }
        head
    }
    fn meta(&self, name: &str) -> &str {
        self.meta.get(name).map(String::as_str).unwrap_or("")
    }
    fn metadata(&self) -> PageMetadata {
        let graph = OpenGraphMetadata {
            title: bound(self.meta("og:title"), 500),
            description: bound(self.meta("og:description"), 1000),
            image_url: link(
                &self.base,
                first(&[
                    self.meta("og:image"),
                    self.meta("og:image:secure_url"),
                    self.meta("og:image:url"),
                ]),
            ),
            r#type: bound(self.meta("og:type"), 200),
            site_name: bound(self.meta("og:site_name"), 200),
        };
        let structure = StructuredData::default().read(&self.scripts);
        let published = date(self.meta("article:published_time"));
        let modified = date(self.meta("article:modified_time"));
        let canonical = self
            .links
            .iter()
            .filter(|node| relation(node, "canonical"))
            .map(|n| link(&self.base, n.attr("href").unwrap_or("")))
            .find(|v| !v.is_empty())
            .unwrap_or_default();
        PageMetadata {
            title: self.title.clone(),
            description: bound(self.meta("description"), 1000),
            canonical_url: canonical,
            open_graph: graph,
            published_at: published
                .clone()
                .or_else(|| structure.date_published.clone()),
            modified_at: modified
                .clone()
                .or_else(|| structure.date_modified.clone())
                .or_else(|| date(self.meta("og:updated_time"))),
            article_published_at: published,
            article_modified_at: modified,
            structured_data: structure,
            ..Default::default()
        }
    }
}
fn relation(node: &ElementRef<'_>, rel: &str) -> bool {
    node.attr("rel")
        .unwrap_or("")
        .split_whitespace()
        .any(|v| rel.eq_ignore_ascii_case(v))
}
#[derive(Default)]
struct StructuredData {
    visited: usize,
    fallback: Option<StructuredDataMetadata>,
}
fn string(value: &Value) -> &str {
    match value {
        Value::String(v) => v.trim(),
        Value::Array(items) => items
            .iter()
            .map(string)
            .find(|v| !v.is_empty())
            .unwrap_or(""),
        Value::Object(fields) => fields.get("@value").map(string).unwrap_or(""),
        _ => "",
    }
}
fn article(value: &Value) -> bool {
    if let Some(items) = value.as_array() {
        return items.iter().any(article);
    }
    let name = value.as_str().unwrap_or("");
    let name = name
        .strip_prefix("https://schema.org/")
        .or_else(|| name.strip_prefix("http://schema.org/"))
        .unwrap_or(name);
    matches!(
        name,
        "Article"
            | "BlogPosting"
            | "NewsArticle"
            | "TechArticle"
            | "ScholarlyArticle"
            | "Report"
            | "LiveBlogPosting"
            | "SocialMediaPosting"
            | "DiscussionForumPosting"
            | "AnalysisNewsArticle"
            | "OpinionNewsArticle"
            | "ReportageNewsArticle"
            | "ReviewNewsArticle"
            | "BackgroundNewsArticle"
            | "Posting"
    )
}
impl StructuredData {
    fn read(mut self, scripts: &[String]) -> StructuredDataMetadata {
        for script in scripts {
            if let Ok(node) = serde_json::from_str(script)
                && let Some(article) = self.search(&node, 0)
            {
                return article;
            }
        }
        self.fallback.unwrap_or_default()
    }
    fn search(&mut self, node: &Value, depth: usize) -> Option<StructuredDataMetadata> {
        if depth > 8 || self.visited >= 500 {
            return None;
        }
        self.visited += 1;
        if let Some(items) = node.as_array() {
            for item in items {
                if self.visited >= 500 {
                    break;
                }
                if let Some(found) = self.search(item, depth + 1) {
                    return Some(found);
                }
            }
        }
        if node.is_object() {
            let candidate = StructuredDataMetadata {
                r#type: string(&node["@type"]).into(),
                headline: bound(
                    first(&[string(&node["headline"]), string(&node["name"])]),
                    500,
                ),
                date_published: date(string(&node["datePublished"])),
                date_modified: date(string(&node["dateModified"])),
            };
            if article(&node["@type"]) {
                return Some(candidate);
            }
            if self.fallback.is_none()
                && (candidate.date_published.is_some() || !string(&node["headline"]).is_empty())
            {
                self.fallback = Some(candidate);
            }
            for key in ["@graph", "mainEntity", "mainEntityOfPage"] {
                if let Some(child) = node.get(key)
                    && let Some(found) = self.search(child, depth + 1)
                {
                    return Some(found);
                }
            }
        }
        None
    }
}
pub(crate) fn metadata(doc: &Document) -> PageMetadata {
    let tree = html_document(doc);
    let mut value = Head::scan(&tree, &doc.url).metadata();
    value.is_truncated = doc.truncated;
    value
}
pub(crate) fn discover(doc: &Document) -> DiscoveredFeeds {
    let tree = html_document(doc);
    let head = Head::scan(&tree, &doc.url);
    let mut feeds = Vec::new();
    let mut seen = HashSet::new();
    for node in &head.links {
        let media = node
            .attr("type")
            .unwrap_or("")
            .split(';')
            .next()
            .unwrap_or("")
            .trim()
            .to_ascii_lowercase();
        if !relation(node, "alternate")
            || relation(node, "stylesheet")
            || !matches!(
                media.as_str(),
                "application/rss+xml" | "application/atom+xml" | "application/feed+json"
            )
        {
            continue;
        }
        let resolved = link(&head.base, node.attr("href").unwrap_or(""));
        let url = resolved.split('#').next().unwrap_or("");
        if !url.is_empty() && seen.insert(url.to_owned()) {
            feeds.push(DiscoveredFeed {
                url: url.into(),
                media_type: media,
                title: bound(node.attr("title").unwrap_or(""), 500),
            });
            if feeds.len() == 20 {
                break;
            }
        }
    }
    DiscoveredFeeds {
        page_title: head.title,
        feeds,
        is_truncated: doc.truncated,
        ..Default::default()
    }
}
pub(crate) fn page(doc: &Document, limit: usize) -> Page {
    let mut result = Page {
        content_type: if doc.media.is_empty() {
            "text/html".into()
        } else {
            doc.media.clone()
        },
        ..Default::default()
    };
    let text = if doc.media == "text/plain" {
        decode(&doc.bytes, &doc.charset).trim().to_owned()
    } else {
        let tree = html_document(doc);
        let meta = Head::scan(&tree, &doc.url).metadata();
        result.title = first(&[&meta.title, &meta.open_graph.title]).into();
        result.description = first(&[&meta.description, &meta.open_graph.description]).into();
        result.site_name = meta.open_graph.site_name;
        result.canonical_url = meta.canonical_url;
        result.published_at = meta.published_at;
        Readable::default().collect(&tree)
    };
    result.is_text_truncated = text.chars().count() > limit;
    result.text = truncate(&text, limit, true);
    result
}
