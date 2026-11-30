// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, Config};
use dex_connectors_sdk::{
    FailureKind,
    providerhttp::{
        AddressPolicy, AddressRefusal, ProviderHttpRequest, address_refusal_reason,
        parse_retry_after,
    },
};
use flate2::read::MultiGzDecoder;
use std::{
    collections::HashMap,
    io::{self, Read},
    net::IpAddr,
    time::SystemTime,
};
use ureq::unversioned::{
    resolver::{ResolvedSocketAddrs, Resolver},
    transport::{DefaultConnector, NextTimeout},
};
use url::{Host, Url};

pub(crate) const FEED: &str = "application/feed+json, application/atom+xml, application/rss+xml, application/rdf+xml;q=0.9, application/xml;q=0.8, text/xml;q=0.8, application/json;q=0.7, */*;q=0.5";
pub(crate) const HEAD: &str = "text/html, application/xhtml+xml;q=0.9, */*;q=0.1";
pub(crate) const PAGE: &str = "text/html, application/xhtml+xml;q=0.9, text/plain;q=0.8, */*;q=0.1";
pub(crate) const SITEMAP: &str =
    "application/xml, text/xml;q=0.9, application/gzip;q=0.8, */*;q=0.5";

/// A streamed HTTP response. Dropping the body ends a prefix read.
pub struct SiteResponse {
    /// HTTP status returned by the site.
    pub status: u16,
    /// HTTP header names and values. Names are compared case-insensitively.
    pub headers: HashMap<String, String>,
    /// Response bytes after HTTP content decoding.
    pub body: Box<dyn Read + Send>,
}
/// Performs one GET without following redirects. Implementations must enforce public HTTPS when dialing.
pub trait SiteTransport: Send + Sync {
    /// Return response headers and a streaming body, or an I/O error for an incomplete request.
    fn get(&self, request: &ProviderHttpRequest) -> io::Result<SiteResponse>;
}
#[derive(Debug, Default)]
struct PublicResolver;
fn retain_address<const N: usize>(
    addresses: &mut ureq::unversioned::resolver::ArrayVec<std::net::SocketAddr, N>,
    address: std::net::SocketAddr,
) {
    if addresses.len() < N {
        addresses.push(address);
    }
}
impl Resolver for PublicResolver {
    fn resolve(
        &self,
        uri: &ureq::http::Uri,
        _config: &ureq::config::Config,
        timeout: NextTimeout,
    ) -> Result<ResolvedSocketAddrs, ureq::Error> {
        use std::net::ToSocketAddrs;
        let host = uri
            .host()
            .ok_or(ureq::Error::HostNotFound)?
            .trim_matches(['[', ']'])
            .to_owned();
        let port = uri.port_u16().unwrap_or(443);
        let (send, receive) = std::sync::mpsc::sync_channel(1);
        std::thread::Builder::new()
            .name("web-feed-dns".into())
            .spawn(move || {
                // The caller may have reached its DNS timeout while the system resolver was running.
                let _ = send.send((host.as_str(), port).to_socket_addrs());
            })?;
        let resolved = receive
            .recv_timeout(*timeout.after)
            .map_err(|_| ureq::Error::Timeout(timeout.reason))?
            .map_err(|error| {
                let message = error.to_string().to_ascii_lowercase();
                if error.kind() == io::ErrorKind::NotFound
                    || message.contains("name or service not known")
                    || message.contains("nodename nor servname provided")
                {
                    ureq::Error::HostNotFound
                } else {
                    ureq::Error::Io(error)
                }
            })?;
        let mut answers = self.empty();
        for address in resolved {
            if let Some(reason) =
                address_refusal_reason(address.ip(), "https", AddressPolicy::PublicHttps)
            {
                return Err(ureq::Error::Other(Box::new(AddressRefusal::new(reason))));
            }
            retain_address(&mut answers, address);
        }
        if answers.is_empty() {
            return Err(ureq::Error::HostNotFound);
        }
        Ok(answers)
    }
}
pub(crate) struct PublicTransport(ureq::Agent);
impl PublicTransport {
    pub(crate) fn new(config: &Config) -> Self {
        let agent = ureq::Agent::config_builder()
            .proxy(None)
            .https_only(true)
            .http_status_as_error(false)
            .max_redirects(0)
            .max_redirects_will_error(false)
            .max_idle_connections(0)
            .timeout_global(Some(config.timeout))
            .tls_config(
                ureq::tls::TlsConfig::builder()
                    .root_certs(ureq::tls::RootCerts::PlatformVerifier)
                    .build(),
            )
            .build();
        Self(ureq::Agent::with_parts(
            agent,
            DefaultConnector::default(),
            PublicResolver,
        ))
    }
}
impl SiteTransport for PublicTransport {
    fn get(&self, request: &ProviderHttpRequest) -> io::Result<SiteResponse> {
        let mut get = self.0.get(&request.url);
        for (name, value) in &request.headers {
            get = get.header(name, value);
        }
        let response = get.call().map_err(io::Error::other)?;
        let (parts, body) = response.into_parts();
        Ok(SiteResponse {
            status: parts.status.as_u16(),
            headers: parts
                .headers
                .iter()
                .filter_map(|(name, value)| {
                    Some((name.as_str().to_owned(), value.to_str().ok()?.to_owned()))
                })
                .collect(),
            body: Box::new(body.into_reader()),
        })
    }
}
pub(crate) struct ReadError {
    pub(crate) branch: &'static str,
    pub(crate) kind: FailureKind,
    pub(crate) message: &'static str,
    pub(crate) delay: f64,
}
impl ReadError {
    fn new(branch: &'static str, kind: FailureKind, message: &'static str) -> Self {
        Self {
            branch,
            kind,
            message,
            delay: 0.,
        }
    }
    pub(crate) fn invalid(message: &'static str) -> Self {
        Self::new("invalidResponse", FailureKind::Protocol, message)
    }
    pub(crate) fn defect(message: &'static str) -> Self {
        Self::new("defect", FailureKind::Validation, message)
    }
    fn refusal() -> Self {
        Self::new(
            "unreachable",
            FailureKind::Validation,
            "The URL resolves to a disallowed address",
        )
    }
    fn network(error: io::Error) -> Self {
        if let Some(error) = error
            .get_ref()
            .and_then(|e| e.downcast_ref::<ureq::Error>())
        {
            match error {
                ureq::Error::Other(e) if e.downcast_ref::<AddressRefusal>().is_some() => {
                    return Self::refusal();
                }
                ureq::Error::HostNotFound => {
                    return Self::new(
                        "unreachable",
                        FailureKind::Transport,
                        "The host does not exist",
                    );
                }
                ureq::Error::Rustls(rustls::Error::InvalidCertificate(_)) => {
                    return Self::new(
                        "unreachable",
                        FailureKind::Transport,
                        "The site's certificate failed verification",
                    );
                }
                _ => {}
            }
        }
        Self::new(
            "retry",
            FailureKind::Transport,
            "The request failed before a complete response arrived",
        )
    }
}
pub(crate) struct Document {
    pub(crate) url: Url,
    pub(crate) status: u16,
    pub(crate) etag: String,
    pub(crate) modified: String,
    pub(crate) media: String,
    pub(crate) charset: String,
    pub(crate) bytes: Vec<u8>,
    pub(crate) truncated: bool,
}
pub(crate) fn safe_header(value: &str, size: usize) -> bool {
    value.len() <= size && value.bytes().all(|b| (32..=126).contains(&b))
}
fn target(value: &str) -> Result<Url, ReadError> {
    let value = value.trim();
    let invalid =
        || ReadError::defect("Expected an absolute HTTP or HTTPS URL without user information");
    if value.len() > 2048
        || value
            .chars()
            .any(|c| c.is_whitespace() || c.is_control() || c == '\\')
    {
        return Err(invalid());
    }
    let authority = value
        .split_once("://")
        .map(|(_, rest)| rest.split(['/', '?', '#']).next().unwrap_or(""))
        .ok_or_else(invalid)?;
    if authority.contains('@') || authority.is_empty() {
        return Err(invalid());
    }
    let mut url = Url::parse(value).map_err(|_| invalid())?;
    if !matches!(url.scheme(), "https" | "http")
        || !url.has_host()
        || !url.username().is_empty()
        || url.password().is_some()
    {
        return Err(invalid());
    }
    if url.scheme() == "http" {
        if url.port().is_some() {
            return Err(invalid());
        }
        url.set_scheme("https").map_err(|_| invalid())?;
    }
    url.set_fragment(None);
    Ok(url)
}
fn accepts(accept: &str, media: &str) -> bool {
    if media.is_empty() {
        return true;
    }
    if accept == HEAD || accept == PAGE {
        return matches!(media, "text/html" | "application/xhtml+xml")
            || (accept == PAGE && media == "text/plain");
    }
    if media.starts_with("text/") {
        return !matches!(media, "text/css" | "text/javascript");
    }
    matches!(
        media,
        "application/xml" | "application/octet-stream" | "application/gzip" | "application/x-gzip"
    ) || media.starts_with("application/")
        && (media.ends_with("+xml")
            || accept == FEED && (media == "application/json" || media.ends_with("+json")))
}
fn bounded(reader: impl Read, limit: usize) -> io::Result<Vec<u8>> {
    let mut bytes = Vec::new();
    reader.take(limit as u64 + 1).read_to_end(&mut bytes)?;
    Ok(bytes)
}
pub(crate) fn fetch(
    client: &Client,
    raw: &str,
    accept: &str,
    etag: &str,
    modified: &str,
    now: SystemTime,
) -> Result<Document, ReadError> {
    let mut url = target(raw)?;
    if !safe_header(etag, 1024) || !safe_header(modified, 1024) {
        return Err(ReadError::defect(
            "Validators must contain at most 1024 printable ASCII characters",
        ));
    }
    for hop in 0..=5 {
        let literal = match url.host() {
            Some(Host::Ipv4(ip)) => Some(IpAddr::V4(ip)),
            Some(Host::Ipv6(ip)) => Some(IpAddr::V6(ip)),
            _ => None,
        };
        if literal
            .and_then(|ip| address_refusal_reason(ip, "https", AddressPolicy::PublicHttps))
            .is_some()
        {
            return Err(ReadError::refusal());
        }
        let mut request = ProviderHttpRequest::new("GET", url.as_str())
            .header("Accept", accept)
            .header("User-Agent", &client.config.user_agent);
        if !etag.is_empty() {
            request = request.header("If-None-Match", etag);
        }
        if !modified.is_empty() {
            request = request.header("If-Modified-Since", modified);
        }
        let response = client.transport.get(&request).map_err(ReadError::network)?;
        let status = response.status;
        let header = |key: &str| {
            response
                .headers
                .iter()
                .find(|(name, _)| name.eq_ignore_ascii_case(key))
                .map(|(_, v)| v.as_str())
                .unwrap_or("")
        };
        if matches!(status, 301 | 302 | 303 | 307 | 308) {
            let location = header("location").trim();
            let invalid = || {
                ReadError::invalid(
                    "The redirect has no usable location or exceeds the redirect limit",
                )
            };
            if hop == 5 || location.is_empty() || location.len() > 2048 {
                return Err(invalid());
            }
            url = target(url.join(location).map_err(|_| invalid())?.as_str())
                .map_err(|_| invalid())?;
            continue;
        }
        let validator = |name: &str, previous: &str| {
            let value = header(name);
            if !value.is_empty() && safe_header(value, 1024) {
                value.to_owned()
            } else if status == 304 {
                previous.to_owned()
            } else {
                String::new()
            }
        };
        let mut doc = Document {
            url,
            status,
            etag: validator("etag", etag),
            modified: validator("last-modified", modified),
            media: String::new(),
            charset: String::new(),
            bytes: Vec::new(),
            truncated: false,
        };
        match status {
            304 if !etag.is_empty() || !modified.is_empty() => return Ok(doc),
            404 | 410 => {
                return Err(ReadError::new(
                    "notFound",
                    FailureKind::NotFound,
                    "The document was not found",
                ));
            }
            408 | 425 | 429 | 500..=599 => {
                let mut error = ReadError::new(
                    "retry",
                    if status == 429 {
                        FailureKind::RateLimit
                    } else {
                        FailureKind::Availability
                    },
                    "The site is temporarily unavailable",
                );
                error.delay = parse_retry_after(header("retry-after"), now);
                return Err(error);
            }
            400.. => {
                return Err(ReadError::new(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "The site refused the request",
                ));
            }
            204 => return Err(ReadError::invalid("The site returned no document")),
            200..=299 => {}
            _ => return Err(ReadError::invalid("Unexpected response status")),
        }
        let mut mime = header("content-type").split(';');
        doc.media = mime.next().unwrap_or("").trim().to_ascii_lowercase();
        if !accepts(accept, &doc.media) {
            return Err(ReadError::invalid("The document media type is unsupported"));
        }
        doc.charset = mime
            .filter_map(|v| v.split_once('='))
            .find(|(name, _)| name.trim().eq_ignore_ascii_case("charset"))
            .map(|(_, v)| v.trim().trim_matches('"').to_owned())
            .unwrap_or_default();
        let prefix = accept == HEAD;
        let limit = if prefix {
            client.config.max_page_bytes
        } else {
            client.config.max_document_bytes
        };
        doc.bytes = bounded(response.body, limit).map_err(ReadError::network)?;
        if doc.bytes.len() <= limit
            && (accept == FEED || accept == SITEMAP)
            && doc.bytes.starts_with(&[31, 139])
        {
            doc.bytes = bounded(MultiGzDecoder::new(&doc.bytes[..]), limit)
                .map_err(|_| ReadError::invalid("Malformed gzip document"))?;
        }
        if doc.bytes.len() > limit {
            if !prefix {
                return Err(ReadError::new(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "The document exceeds the configured byte limit",
                ));
            }
            doc.bytes.truncate(limit);
            doc.truncated = true;
        }
        return Ok(doc);
    }
    Err(ReadError::invalid("Too many redirects"))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Write;
    use std::sync::Arc;

    struct Fixture(Vec<u8>, &'static str);
    impl SiteTransport for Fixture {
        fn get(&self, _: &ProviderHttpRequest) -> io::Result<SiteResponse> {
            Ok(SiteResponse {
                status: 200,
                headers: HashMap::from([("Content-Type".into(), self.1.into())]),
                body: Box::new(io::Cursor::new(self.0.clone())),
            })
        }
    }
    fn client(bytes: Vec<u8>, media: &'static str) -> Client {
        Client::with_transport(
            Config {
                max_document_bytes: 1024,
                max_page_bytes: 1024,
                ..Default::default()
            },
            Arc::new(Fixture(bytes, media)),
            SystemTime::now,
        )
        .unwrap()
    }
    #[test]
    fn bounds_gzip_after_decompression() {
        let mut encoder = flate2::write::GzEncoder::new(Vec::new(), flate2::Compression::default());
        encoder.write_all(&[b'x'; 8192]).unwrap();
        let result = fetch(
            &client(encoder.finish().unwrap(), "application/gzip"),
            "https://example.com/feed",
            FEED,
            "",
            "",
            SystemTime::now(),
        );
        assert!(matches!(
            result,
            Err(ReadError {
                kind: FailureKind::ResponseTooLarge,
                ..
            })
        ));
    }
    #[test]
    fn parses_only_the_bounded_html_prefix() {
        let mut bytes = b"<title>First</title>".to_vec();
        bytes.resize(1900, b' ');
        let site = client(bytes, "text/html");
        let doc = fetch(
            &site,
            "https://example.com/",
            HEAD,
            "",
            "",
            SystemTime::now(),
        )
        .ok()
        .unwrap();
        assert_eq!(doc.bytes.len(), 1024);
        assert!(doc.truncated);
        assert_eq!(crate::html::metadata(&doc).title, "First");
    }
}
