// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::*;
use serde::Deserialize;
use serde_json::Value;
use url::Url;

fn resource<T: serde::de::DeserializeOwned>(data: &[u8]) -> Option<T> {
    if data.iter().find(|byte| !byte.is_ascii_whitespace()) != Some(&b'{') {
        return None;
    }
    serde_json::from_slice(data).ok()
}

type ReadRequest = Option<(String, Option<Value>)>;

fn valid_http_url(value: &str) -> bool {
    let bytes = value.as_bytes();
    if bytes.iter().enumerate().any(|(index, byte)| {
        byte.is_ascii_control()
            || (*byte == b'%'
                && !bytes
                    .get(index + 1..index + 3)
                    .is_some_and(|pair| pair.iter().all(u8::is_ascii_hexdigit)))
    }) {
        return false;
    }
    Url::parse(value).is_ok_and(|url| {
        matches!(url.scheme(), "http" | "https")
            && url.has_host()
            && url.username().is_empty()
            && url.password().is_none()
            && url.query().unwrap_or("").is_empty()
            && url.fragment().unwrap_or("").is_empty()
    }) && value
        .split_once("://")
        .is_some_and(|(_, host)| !host.split('/').next().unwrap_or("").contains('@'))
}
fn escaped_path_segment(value: &str) -> String {
    use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
    const ESCAPE: &AsciiSet = &NON_ALPHANUMERIC
        .remove(b'-')
        .remove(b'.')
        .remove(b'_')
        .remove(b'~')
        .remove(b':')
        .remove(b'$')
        .remove(b'&')
        .remove(b'=')
        .remove(b'+')
        .remove(b'@');
    utf8_percent_encode(value, ESCAPE).to_string()
}
fn site_path(client: &Client, site: &str) -> Option<String> {
    let domain = site.strip_prefix("sc-domain:").is_some_and(|name| {
        (2..=253).contains(&name.len())
            && name.as_bytes()[0].is_ascii_alphanumeric()
            && name
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'-'))
    });
    (domain || (site.ends_with('/') && valid_http_url(site))).then(|| {
        format!(
            "{}/webmasters/v3/sites/{}",
            client.sites_endpoint,
            escaped_path_segment(site)
        )
    })
}
fn valid_site(site: &Site) -> bool {
    !site.site_url.is_empty()
        && matches!(
            site.permission_level.as_str(),
            "siteOwner" | "siteFullUser" | "siteRestrictedUser" | "siteUnverifiedUser"
        )
}
pub(super) fn list_sites_request(client: &Client, _: &ListSitesInput) -> ReadRequest {
    Some((
        format!("{}/webmasters/v3/sites", client.sites_endpoint),
        None,
    ))
}
pub(super) fn list_sites_response(data: &[u8], _: &ListSitesInput) -> Option<SitesPage> {
    #[derive(Deserialize)]
    struct Entries {
        #[serde(rename = "siteEntry")]
        entries: Option<Vec<Site>>,
    }
    let sites = resource::<Entries>(data)?.entries.unwrap_or_default();
    (sites.len() <= 1000 && sites.iter().all(valid_site)).then_some(SitesPage { sites })
}
pub(super) fn get_site_request(client: &Client, input: &GetSiteInput) -> ReadRequest {
    Some((site_path(client, &input.site_url)?, None))
}
pub(super) fn get_site_response(data: &[u8], input: &GetSiteInput) -> Option<Site> {
    let site: Site = resource(data)?;
    (valid_site(&site) && site.site_url == input.site_url).then_some(site)
}
pub(super) fn query_search_analytics_request(
    client: &Client,
    input: &QuerySearchAnalyticsInput,
) -> ReadRequest {
    let date = |s: &str| {
        (s.len() == 10)
            .then(|| chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").ok())
            .flatten()
    };
    if date(&input.start_date)? > date(&input.end_date)?
        || !(0..=25000).contains(&input.row_limit)
        || input.start_row < 0
        || !matches!(
            input.search_type.as_str(),
            "" | "web" | "image" | "video" | "news" | "discover" | "googleNews" | "webMultimodal"
        )
    {
        return None;
    }
    let mut seen = std::collections::HashSet::new();
    if !input.dimensions.iter().all(|name| {
        matches!(
            name.as_str(),
            "date"
                | "hour"
                | "query"
                | "page"
                | "country"
                | "device"
                | "searchAppearance"
                | "brandedClassification"
        ) && seen.insert(name)
    }) {
        return None;
    }
    let mut body = serde_json::to_value(input).ok()?;
    body.as_object_mut()?.remove("siteUrl");
    Some((
        format!(
            "{}/searchAnalytics/query",
            site_path(client, &input.site_url)?
        ),
        Some(body),
    ))
}
pub(super) fn query_search_analytics_response(
    data: &[u8],
    _: &QuerySearchAnalyticsInput,
) -> Option<SearchAnalyticsResult> {
    let result: SearchAnalyticsResult = resource(data)?;
    (result.rows.len() <= 25000
        && result.rows.iter().all(|row| {
            (0.0..=1.0).contains(&row.ctr)
                && row.impressions >= 0.0
                && row.clicks >= 0.0
                && row.position >= 0.0
        }))
    .then_some(result)
}
pub(super) fn list_sitemaps_request(client: &Client, input: &ListSitemapsInput) -> ReadRequest {
    let mut url = format!("{}/sitemaps", site_path(client, &input.site_url)?);
    if !input.sitemap_index.is_empty() {
        if !valid_http_url(&input.sitemap_index) {
            return None;
        }
        url.push('?');
        url.push_str(
            &form_urlencoded::Serializer::new(String::new())
                .append_pair("sitemapIndex", &input.sitemap_index)
                .finish(),
        );
    }
    Some((url, None))
}
pub(super) fn list_sitemaps_response(data: &[u8], _: &ListSitemapsInput) -> Option<SitemapsPage> {
    #[derive(Deserialize)]
    struct Entries {
        sitemap: Option<Vec<Sitemap>>,
    }
    let sitemaps = resource::<Entries>(data)?.sitemap.unwrap_or_default();
    (sitemaps.len() <= 10000 && sitemaps.iter().all(|s| valid_http_url(&s.path)))
        .then_some(SitemapsPage { sitemaps })
}
pub(super) fn get_sitemap_request(client: &Client, input: &GetSitemapInput) -> ReadRequest {
    if !valid_http_url(&input.feed_path) {
        return None;
    }
    Some((
        format!(
            "{}/sitemaps/{}",
            site_path(client, &input.site_url)?,
            escaped_path_segment(&input.feed_path)
        ),
        None,
    ))
}
pub(super) fn get_sitemap_response(data: &[u8], input: &GetSitemapInput) -> Option<Sitemap> {
    let sitemap: Sitemap = resource(data)?;
    (sitemap.path == input.feed_path).then_some(sitemap)
}
pub(super) fn inspect_url_request(client: &Client, input: &InspectURLInput) -> ReadRequest {
    site_path(client, &input.site_url)?;
    if !valid_http_url(&input.inspection_url) {
        return None;
    }
    if !input.language_code.is_empty() {
        let mut parts = input.language_code.split('-');
        let first = parts.next()?;
        if !(2..=3).contains(&first.len())
            || !first.bytes().all(|b| b.is_ascii_alphabetic())
            || !parts
                .all(|p| (2..=8).contains(&p.len()) && p.bytes().all(|b| b.is_ascii_alphanumeric()))
        {
            return None;
        }
    }
    Some((
        format!(
            "{}/v1/urlInspection/index:inspect",
            client.inspection_endpoint
        ),
        Some(serde_json::to_value(input).ok()?),
    ))
}
pub(super) fn inspect_url_response(
    data: &[u8],
    _: &InspectURLInput,
) -> Option<URLInspectionResult> {
    #[derive(Deserialize)]
    struct Inspection {
        #[serde(rename = "inspectionResult")]
        result: URLInspectionResult,
    }
    let result = resource::<Inspection>(data)?.result;
    (!result.index_status_result.verdict.is_empty()).then_some(result)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sitemap_counts_preserve_integers_and_reject_invalid_tokens() {
        let input = GetSitemapInput {
            site_url: "sc-domain:example.com".into(),
            feed_path: "https://example.com/feed".into(),
        };
        let decode = |token: &str| {
            let body = format!(r#"{{"path":"https://example.com/feed","errors":{token}}}"#);
            get_sitemap_response(body.as_bytes(), &input)
        };
        for token in ["9223372036854775807", r#""9223372036854775807""#] {
            let sitemap = decode(token).unwrap();
            assert_eq!(sitemap.errors, Some(i64::MAX));
            assert_eq!(
                serde_json::to_value(sitemap).unwrap()["errors"].as_i64(),
                Some(i64::MAX)
            );
        }
        for token in ["-1", "9223372036854775808", "1.5", "1e1", r#""01""#, "{}"] {
            assert!(decode(token).is_none(), "{token}");
        }
    }
}
