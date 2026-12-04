// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::fetch::{Document, ReadError};
use chrono::{DateTime, NaiveDate, NaiveDateTime, SecondsFormat, Utc};
use roxmltree::Node;
use url::Url;

pub(crate) fn stamp(time: DateTime<Utc>) -> String {
    let raw = time.to_rfc3339_opts(SecondsFormat::Nanos, true);
    let raw = raw
        .trim_end_matches('Z')
        .trim_end_matches('0')
        .trim_end_matches('.');
    format!("{raw}Z")
}
pub(crate) fn space(s: &str) -> String {
    s.split_whitespace().collect::<Vec<_>>().join(" ")
}
pub(crate) fn truncate(s: &str, limit: usize, multiline: bool) -> String {
    if s.chars().count() <= limit {
        return s.into();
    }
    let mut cut: String = s.chars().take(limit.saturating_sub(1)).collect();
    if let Some(pos) = cut.rfind(|c| c == ' ' || multiline && c == '\n')
        && pos > cut.len() / 2
    {
        cut.truncate(pos);
    }
    format!("{}…", cut.trim_end())
}
pub(crate) fn bound(s: &str, n: usize) -> String {
    truncate(&space(s), n, false)
}
pub(crate) fn first<'a>(values: &[&'a str]) -> &'a str {
    values
        .iter()
        .map(|v| v.trim())
        .find(|v| !v.is_empty())
        .unwrap_or("")
}
pub(crate) fn link(base: &Url, href: &str) -> String {
    if href.trim().is_empty() {
        return String::new();
    }
    base.join(href.trim())
        .ok()
        .filter(|url| {
            matches!(url.scheme(), "https" | "http")
                && url.has_host()
                && url.username().is_empty()
                && url.password().is_none()
                && url.as_str().len() <= 2048
        })
        .map(|v| v.to_string())
        .unwrap_or_default()
}
pub(crate) fn date(raw: &str) -> Option<String> {
    let raw = space(raw);
    if raw.is_empty() || raw.len() > 64 {
        return None;
    }
    let accept = |time: DateTime<Utc>| (time.timestamp() >= 86400).then(|| stamp(time));
    if let Ok(time) = DateTime::parse_from_rfc3339(&raw) {
        return accept(time.to_utc());
    }
    if let Ok(time) = DateTime::parse_from_rfc2822(&raw) {
        return accept(time.to_utc());
    }
    for fmt in [
        "%Y-%m-%dT%H:%M:%S%.f%z",
        "%Y-%m-%dT%H:%M%:z",
        "%Y-%m-%d %H:%M:%S%.f %z",
        "%Y-%m-%d %H:%M:%S%.f%:z",
    ] {
        if let Ok(time) = DateTime::parse_from_str(&raw, fmt) {
            return accept(time.to_utc());
        }
    }
    for fmt in [
        "%Y-%m-%dT%H:%M:%S%.f",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%d %H:%M:%S%.f",
        "%Y-%m-%d %H:%M",
        "%a %b %e %H:%M:%S %Y",
    ] {
        if let Ok(time) = NaiveDateTime::parse_from_str(&raw, fmt) {
            return accept(time.and_utc());
        }
    }
    let mut short = raw.clone();
    if [4, 7].contains(&short.len()) {
        short.push_str(if short.len() == 4 { "-01-01" } else { "-01" });
    }
    if let Ok(time) = NaiveDate::parse_from_str(&short, "%Y-%m-%d") {
        return accept(time.and_hms_opt(0, 0, 0)?.and_utc());
    }
    static WEEKDAY: std::sync::LazyLock<regex::Regex> = std::sync::LazyLock::new(|| {
        regex::Regex::new(r"(?i)^(mon(day)?|tue(sday)?|wed(nesday)?|thu(rsday)?|fri(day)?|sat(urday)?|sun(day)?),?\s*").unwrap()
    });
    static HYPHEN_DATE: std::sync::LazyLock<regex::Regex> = std::sync::LazyLock::new(|| {
        regex::Regex::new(r"^(\d{1,2})-([A-Za-z]+)-(\d{2,4})").unwrap()
    });
    let raw = WEEKDAY.replace(&raw, "");
    let mail = HYPHEN_DATE
        .replace(&raw, "$1 $2 $3")
        .replace(',', "")
        .replace("GMT+", "+")
        .replace("GMT-", "-");
    let mut parts: Vec<String> = mail.split_whitespace().map(str::to_owned).collect();
    let months = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ];
    for part in &mut parts {
        if let Some(month) = months.iter().find(|month| month.eq_ignore_ascii_case(part)) {
            *part = month[..3].into();
        } else if part.eq_ignore_ascii_case("Sept") {
            *part = "Sep".into();
        }
    }
    if let Some(zone) = parts.last_mut() {
        let offset = match zone.to_ascii_uppercase().as_str() {
            "UTC" | "UT" | "GMT" | "Z" => Some("+0000"),
            "EST" => Some("-0500"),
            "EDT" => Some("-0400"),
            "CST" => Some("-0600"),
            "CDT" => Some("-0500"),
            "MST" => Some("-0700"),
            "MDT" => Some("-0600"),
            "PST" => Some("-0800"),
            "PDT" => Some("-0700"),
            "CET" => Some("+0100"),
            "CEST" => Some("+0200"),
            "BST" => Some("+0100"),
            "IST" => Some("+0530"),
            "JST" => Some("+0900"),
            "AEST" => Some("+1000"),
            _ => None,
        };
        if let Some(offset) = offset {
            *zone = offset.into();
        }
    }
    if parts.len() >= 2
        && parts[parts.len() - 2].starts_with(['+', '-'])
        && parts.last().is_some_and(|v| v.starts_with(['+', '-']))
    {
        parts.pop();
    }
    let mail = parts.join(" ");
    for fmt in [
        "%d %b %Y %H:%M:%S %z",
        "%d %b %Y %H:%M %z",
        "%d %b %y %H:%M:%S %z",
        "%b %d %Y %H:%M:%S %z",
        "%b %d %H:%M:%S %z %Y",
        "%Y-%m-%d %H:%M:%S%.f %z",
    ] {
        if let Ok(time) = DateTime::parse_from_str(&mail, fmt)
            && let Some(stamp) = accept(time.to_utc())
        {
            return Some(stamp);
        }
    }
    for fmt in ["%d %b %Y %H:%M:%S", "%d %b %Y %H:%M", "%b %d %H:%M:%S %Y"] {
        if let Ok(time) = NaiveDateTime::parse_from_str(&mail, fmt) {
            return accept(time.and_utc());
        }
    }
    for fmt in ["%d %b %Y", "%b %d %Y"] {
        if let Ok(date) = NaiveDate::parse_from_str(&mail, fmt) {
            return accept(date.and_hms_opt(0, 0, 0)?.and_utc());
        }
    }
    None
}
pub(crate) fn decode(bytes: &[u8], charset: &str) -> String {
    let encoding = encoding_rs::Encoding::for_bom(bytes)
        .map(|(enc, _)| enc)
        .or_else(|| encoding_rs::Encoding::for_label(charset.as_bytes()))
        .unwrap_or(encoding_rs::UTF_8);
    encoding
        .decode(bytes)
        .0
        .trim_start_matches('\u{feff}')
        .to_owned()
}
pub(crate) fn xml_text(doc: &Document) -> String {
    let prefix = String::from_utf8_lossy(&doc.bytes[..doc.bytes.len().min(256)]);
    let encoding = prefix
        .trim_start()
        .strip_prefix("<?xml")
        .and_then(|s| s.split_once("?>"))
        .and_then(|(decl, _)| decl.split_once("encoding"))
        .and_then(|(_, v)| v.trim_start().strip_prefix('='))
        .and_then(|v| {
            let v = v.trim_start();
            let c = v.chars().next()?;
            if !matches!(c, '\'' | '"') {
                return None;
            }
            v[1..].split(c).next()
        })
        .unwrap_or(&doc.charset);
    decode(&doc.bytes, encoding)
}
pub(crate) fn xml(raw: &str) -> Result<roxmltree::Document<'_>, ReadError> {
    let tree = roxmltree::Document::parse(raw.trim_start())
        .map_err(|_| ReadError::invalid("The document is not readable XML"))?;
    if tree
        .descendants()
        .any(|node| node.is_element() && node.ancestors().nth(129).is_some())
    {
        return Err(ReadError::invalid("The XML document is nested too deeply"));
    }
    Ok(tree)
}
pub(crate) fn children<'a, 'b>(
    node: Node<'a, 'b>,
    ns: Option<&str>,
    name: &str,
) -> Vec<Node<'a, 'b>> {
    node.children()
        .filter(|n| {
            n.is_element()
                && n.tag_name().name() == name
                && (ns == Some("*") || n.tag_name().namespace() == ns)
        })
        .collect()
}
pub(crate) fn content(node: Node<'_, '_>) -> String {
    node.descendants()
        .filter(|n| n.is_text())
        .filter_map(|n| n.text())
        .collect::<String>()
        .trim()
        .into()
}
pub(crate) fn field(node: Node<'_, '_>, ns: Option<&str>, name: &str) -> String {
    node.children()
        .find(|n| {
            n.is_element()
                && n.tag_name().name() == name
                && (ns == Some("*") || n.tag_name().namespace() == ns)
        })
        .map(content)
        .unwrap_or_default()
}
pub(crate) fn add(names: &mut Vec<String>, value: &str) {
    let name = bound(value, 200);
    if names.len() < 20 && !name.is_empty() && !names.contains(&name) {
        names.push(name);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn parses_common_site_dates() {
        for (raw, expected) in [
            ("2026-11-10T09:30:00Z", "2026-11-10T09:30:00Z"),
            ("2026-11-10t09:30:00z", "2026-11-10T09:30:00Z"),
            (
                "2026-11-10T09:30:00.123456+01:00",
                "2026-11-10T08:30:00.123456Z",
            ),
            ("2026-11-10T09:30:00+0100", "2026-11-10T08:30:00Z"),
            ("2026-11-10T09:30+01:00", "2026-11-10T08:30:00Z"),
            ("2026-11-10T09:30:00", "2026-11-10T09:30:00Z"),
            ("2026-11-10 09:30:00", "2026-11-10T09:30:00Z"),
            ("2026-11-10 09:30:00 +0000 UTC", "2026-11-10T09:30:00Z"),
            ("2026-11-10 09:30:00 -0800 PST", "2026-11-10T17:30:00Z"),
            ("2026-11-10 09:30:00 UTC", "2026-11-10T09:30:00Z"),
            ("2026-11-10", "2026-11-10T00:00:00Z"),
            ("2026-11", "2026-11-01T00:00:00Z"),
            ("2026", "2026-01-01T00:00:00Z"),
            ("Tue, 10 Nov 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 09:30:00 +0000", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 09:30:00 +01:00", "2026-11-10T08:30:00Z"),
            ("Tue, 10 Nov 2026 09:30:00 UT", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 04:30:00 EST", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 02:30:00 PDT", "2026-11-10T09:30:00Z"),
            ("Tue,10 Nov 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
            (
                "Tuesday, 10 November 2026 09:30:00 Z",
                "2026-11-10T09:30:00Z",
            ),
            ("10 Sept 2026 09:30 GMT", "2026-09-10T09:30:00Z"),
            ("10 nov 2026 09:30:00 gmt", "2026-11-10T09:30:00Z"),
            ("10 Nov 26 09:30:00 GMT", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 09:30:00", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026", "2026-11-10T00:00:00Z"),
            ("Tuesday, 10-Nov-26 09:30:00 GMT", "2026-11-10T09:30:00Z"),
            ("Nov 10, 2026 09:30:00 GMT", "2026-11-10T09:30:00Z"),
            ("Tue Nov 10 09:30:00 2026", "2026-11-10T09:30:00Z"),
            ("Tue Nov 10 09:30:00 +0000 2026", "2026-11-10T09:30:00Z"),
            ("Tue, 10 Nov 2026 09:30:00 GMT+0100", "2026-11-10T08:30:00Z"),
            (
                "  Tue,   10 Nov 2026\n09:30:00 GMT  ",
                "2026-11-10T09:30:00Z",
            ),
        ] {
            assert_eq!(date(raw).as_deref(), Some(expected), "{raw}");
        }
    }
}
