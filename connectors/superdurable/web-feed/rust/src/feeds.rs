// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    document::*,
    fetch::{Document, ReadError},
    html::fragment,
    *,
};
use roxmltree::Node;
use serde_json::Value;
use url::Url;

const DC: Option<&str> = Some("http://purl.org/dc/elements/1.1/");
const CONTENT: Option<&str> = Some("http://purl.org/rss/1.0/modules/content/");
const ATOM: Option<&str> = Some("http://www.w3.org/2005/Atom");
const RDF: &str = "http://www.w3.org/1999/02/22-rdf-syntax-ns#";
fn base(url: &Url, node: Node<'_, '_>) -> Url {
    Url::parse(&link(
        url,
        node.attribute(("http://www.w3.org/XML/1998/namespace", "base"))
            .unwrap_or(""),
    ))
    .unwrap_or_else(|_| url.clone())
}
fn digest(parts: &[&str]) -> String {
    let digest = ring::digest::digest(&ring::digest::SHA256, parts.join("\0").as_bytes());
    use std::fmt::Write;
    let mut value = String::from("sha256:");
    for b in digest.as_ref() {
        write!(&mut value, "{b:02x}").expect("String accepts ASCII");
    }
    value
}
fn finish(mut item: FeedItem) -> FeedItem {
    item.id = first(&[&item.id, &item.link]).into();
    if item.id.is_empty() {
        item.id = digest(&[
            &item.title,
            item.published_at.as_deref().unwrap_or(""),
            item.updated_at.as_deref().unwrap_or(""),
            &item.summary,
        ]);
    }
    if item.id.len() > 2048 {
        item.id = digest(&[&item.id]);
    }
    item.title = bound(&item.title, 500);
    item
}
fn rss_title(raw: &str) -> String {
    bound(&html_escape::decode_html_entities(raw), 500)
}
fn rss(root: Node<'_, '_>, url: &Url, limit: usize, summary: usize, rdf: bool) -> Feed {
    let ns = if rdf {
        let ns = Some("http://purl.org/rss/1.0/");
        if children(root, ns, "channel").is_empty() {
            Some("http://my.netscape.com/rdf/simple/0.9/")
        } else {
            ns
        }
    } else {
        root.tag_name().namespace()
    };
    let channel = children(root, ns, "channel").into_iter().next();
    let parent = channel.unwrap_or(root);
    let base_url = base(&base(url, root), parent);
    let mut nodes = children(parent, ns, "item");
    if nodes.is_empty() {
        nodes = children(root, ns, "item");
    }
    let mut feed = Feed {
        format: Some(if rdf { "rdf" } else { "rss" }.into()),
        item_count: nodes.len() as i64,
        has_more: nodes.len() > limit,
        ..Default::default()
    };
    if let Some(channel) = channel {
        feed.title = rss_title(&field(channel, ns, "title"));
        feed.site_url = link(&base_url, &field(channel, ns, "link"));
        feed.description = bound(&fragment(&field(channel, ns, "description")), 1000);
        feed.updated_at = date(first(&[
            &field(channel, ns, "lastBuildDate"),
            &field(channel, ns, "pubDate"),
            &field(channel, DC, "date"),
        ]));
    }
    for node in nodes.into_iter().take(limit) {
        let item_base = base(&base_url, node);
        let guid = children(node, ns, "guid").into_iter().next();
        let mut location = link(&item_base, &field(node, ns, "link"));
        let identifier = if rdf {
            node.attribute((RDF, "about")).unwrap_or("").into()
        } else {
            guid.map(content).unwrap_or_default()
        };
        if location.is_empty()
            && guid.is_some_and(|it| {
                !it.attribute("isPermaLink")
                    .unwrap_or("")
                    .eq_ignore_ascii_case("false")
            })
        {
            location = link(&item_base, &identifier);
        }
        let mut authors = Vec::new();
        let mut categories = Vec::new();
        for a in children(node, ns, "author") {
            let raw = content(a);
            let author = raw
                .rsplit_once('(')
                .and_then(|(_, end)| end.strip_suffix(')'))
                .or_else(|| raw.split_once('<').map(|(name, _)| name.trim()))
                .unwrap_or(&raw);
            add(&mut authors, author);
        }
        for a in children(node, DC, "creator") {
            add(&mut authors, &content(a));
        }
        for category in children(node, ns, "category")
            .into_iter()
            .chain(children(node, DC, "subject"))
        {
            add(&mut categories, &content(category));
        }
        feed.items.push(finish(FeedItem {
            id: identifier,
            title: rss_title(&field(node, ns, "title")),
            link: location,
            published_at: date(first(&[
                &field(node, ns, "pubDate"),
                &field(node, DC, "date"),
            ])),
            updated_at: date(&field(node, ATOM, "updated")),
            summary: bound(
                &fragment(first(&[
                    &field(node, ns, "description"),
                    &field(node, CONTENT, "encoded"),
                ])),
                summary,
            ),
            authors,
            categories,
        }));
    }
    feed
}
fn atom_text(node: Node<'_, '_>, ns: Option<&str>, name: &str) -> String {
    let Some(child) = children(node, ns, name).into_iter().next() else {
        return String::new();
    };
    let value = content(child);
    if matches!(
        child.attribute("type"),
        Some("html" | "text/html" | "escaped")
    ) || child.attribute("mode") == Some("escaped")
    {
        fragment(&value)
    } else {
        space(&value)
    }
}
fn alternate(node: Node<'_, '_>, ns: Option<&str>, url: &Url) -> String {
    let mut fallback = String::new();
    for it in children(node, ns, "link") {
        if !matches!(it.attribute("rel"), None | Some("" | "alternate")) {
            continue;
        }
        let result = link(&base(url, it), it.attribute("href").unwrap_or(""));
        if !result.is_empty()
            && matches!(
                it.attribute("type"),
                None | Some("" | "text/html" | "application/xhtml+xml")
            )
        {
            return result;
        }
        if fallback.is_empty() {
            fallback = result;
        }
    }
    fallback
}
fn atom_authors(node: Node<'_, '_>, ns: Option<&str>) -> Vec<String> {
    let mut names = Vec::new();
    for author in children(node, ns, "author") {
        add(
            &mut names,
            first(&[&field(author, ns, "name"), &field(author, ns, "email")]),
        );
    }
    names
}
fn atom(root: Node<'_, '_>, url: &Url, limit: usize, summary: usize) -> Result<Feed, ReadError> {
    let ns = root.tag_name().namespace();
    if ns != ATOM && ns != Some("http://purl.org/atom/ns#") {
        return Err(ReadError::invalid(
            "The feed element is outside the Atom namespace",
        ));
    }
    let entries = children(root, ns, "entry");
    let base_url = base(url, root);
    let authors = atom_authors(root, ns);
    let mut feed = Feed {
        format: Some("atom".into()),
        title: bound(&atom_text(root, ns, "title"), 500),
        site_url: alternate(root, ns, &base_url),
        description: bound(
            first(&[
                &atom_text(root, ns, "subtitle"),
                &atom_text(root, ns, "tagline"),
            ]),
            1000,
        ),
        updated_at: date(first(&[
            &field(root, ns, "updated"),
            &field(root, ns, "modified"),
        ])),
        item_count: entries.len() as i64,
        has_more: entries.len() > limit,
        ..Default::default()
    };
    for entry in entries.into_iter().take(limit) {
        let mut categories = Vec::new();
        for cat in children(entry, ns, "category") {
            add(
                &mut categories,
                first(&[
                    cat.attribute("term").unwrap_or(""),
                    cat.attribute("label").unwrap_or(""),
                ]),
            );
        }
        let names = atom_authors(entry, ns);
        feed.items.push(finish(FeedItem {
            id: field(entry, ns, "id"),
            title: atom_text(entry, ns, "title"),
            link: alternate(entry, ns, &base(&base_url, entry)),
            published_at: date(first(&[
                &field(entry, ns, "published"),
                &field(entry, ns, "issued"),
                &field(entry, ns, "created"),
            ])),
            updated_at: date(first(&[
                &field(entry, ns, "updated"),
                &field(entry, ns, "modified"),
            ])),
            authors: if names.is_empty() {
                authors.clone()
            } else {
                names
            },
            categories,
            summary: bound(
                first(&[
                    &atom_text(entry, ns, "summary"),
                    &atom_text(entry, ns, "content"),
                ]),
                summary,
            ),
        }));
    }
    Ok(feed)
}
fn text<'a>(node: &'a Value, key: &str) -> &'a str {
    node[key].as_str().unwrap_or("")
}
fn json_authors(node: &Value) -> Vec<String> {
    let mut result = Vec::new();
    if let Some(authors) = node["authors"].as_array().filter(|v| !v.is_empty()) {
        for author in authors {
            add(
                &mut result,
                first(&[text(author, "name"), text(author, "url")]),
            );
        }
    } else {
        let author = &node["author"];
        add(
            &mut result,
            first(&[text(author, "name"), text(author, "url")]),
        );
    }
    result
}
fn json(raw: &[u8], url: &Url, limit: usize, summary: usize) -> Result<Feed, ReadError> {
    let document: Value = serde_json::from_slice(raw)
        .map_err(|_| ReadError::invalid("The JSON Feed is malformed"))?;
    if !text(&document, "version").starts_with("https://jsonfeed.org/version/1") {
        return Err(ReadError::invalid(
            "The document does not declare a JSON Feed 1.x version",
        ));
    }
    let nodes = match document.get("items") {
        None | Some(Value::Null) => &[][..],
        Some(Value::Array(items)) => items.as_slice(),
        Some(_) => return Err(ReadError::invalid("The items field must be an array")),
    };
    let authors = json_authors(&document);
    let mut feed = Feed {
        format: Some("json".into()),
        title: bound(text(&document, "title"), 500),
        site_url: link(url, text(&document, "home_page_url")),
        description: bound(text(&document, "description"), 1000),
        item_count: nodes.len() as i64,
        has_more: nodes.len() > limit,
        ..Default::default()
    };
    for entry in nodes.iter().take(limit) {
        let mut categories = Vec::new();
        if let Some(tags) = entry["tags"].as_array() {
            for tag in tags.iter().filter_map(Value::as_str) {
                add(&mut categories, tag);
            }
        }
        let names = json_authors(entry);
        let id = &entry["id"];
        feed.items.push(finish(FeedItem {
            id: if id.is_number() {
                id.to_string()
            } else {
                id.as_str().unwrap_or("").into()
            },
            title: text(entry, "title").into(),
            link: first(&[
                &link(url, text(entry, "url")),
                &link(url, text(entry, "external_url")),
            ])
            .into(),
            published_at: date(text(entry, "date_published")),
            updated_at: date(text(entry, "date_modified")),
            summary: bound(
                first(&[
                    text(entry, "summary"),
                    text(entry, "content_text"),
                    &fragment(text(entry, "content_html")),
                ]),
                summary,
            ),
            authors: if names.is_empty() {
                authors.clone()
            } else {
                names
            },
            categories,
        }));
    }
    Ok(feed)
}
pub(crate) fn parse(doc: &Document, limit: usize, summary: usize) -> Result<Feed, ReadError> {
    let bytes = doc
        .bytes
        .strip_prefix(&[239, 187, 191])
        .unwrap_or(&doc.bytes)
        .trim_ascii_start();
    if matches!(bytes.first(), Some(b'{' | b'[')) {
        return json(bytes, &doc.url, limit, summary);
    }
    let raw = xml_text(doc);
    let tree = xml(&raw)?;
    let root = tree.root_element();
    match root.tag_name().name() {
        "rss" => Ok(rss(root, &doc.url, limit, summary, false)),
        "RDF" => Ok(rss(root, &doc.url, limit, summary, true)),
        "feed" => atom(root, &doc.url, limit, summary),
        _ => Err(ReadError::invalid("The document is not RSS, RDF or Atom")),
    }
}
