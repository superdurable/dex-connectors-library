// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Credentials;
use dex_connectors_sdk::providerhttp::{ProviderHttpRequest, encode_query_values};
use dex_connectors_sdk::{Call, ValidationError};
use percent_encoding::percent_decode_str;
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use url::Url;

const USER_AGENT: &str = "superdurable-dex-oauth2-http-connector/0.1";

/// A repeat-safe request to the connection's HTTP API.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SendRequestInput {
    /// GET, HEAD, OPTIONS, POST, PUT, PATCH, or DELETE; blank selects GET.
    pub method: String,
    /// Path under the API base URL, beginning with one slash. Set exactly one of path and URL.
    pub path: String,
    /// Absolute URL on the connection's API origin.
    pub url: String,
    /// Parameters to append, preserving the value order for each name.
    pub query: BTreeMap<String, Vec<String>>,
    /// Caller-supplied headers. Transport and credential headers are reserved.
    pub headers: BTreeMap<String, String>,
    /// UTF-8 request body, bounded by the connection. GET and HEAD require an empty body.
    pub body: String,
    /// Optional header carrying the same Dex key on each attempt.
    pub idempotency_key_header: String,
}

/// One POST that should take effect at most once per Dex Step execution.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PostNonIdempotentInput {
    /// Path under the API base URL, beginning with one slash. Set exactly one of path and URL.
    pub path: String,
    /// Absolute URL on the connection's API origin.
    pub url: String,
    /// Parameters to append, preserving the value order for each name.
    pub query: BTreeMap<String, Vec<String>>,
    /// Caller-supplied headers. Transport and credential headers are reserved.
    pub headers: BTreeMap<String, String>,
    /// UTF-8 request body, bounded by the connection. Blank sends an empty body.
    pub body: String,
}

pub(crate) struct RequestPlan<'a> {
    method: String,
    url: Url,
    headers: BTreeMap<String, String>,
    body: &'a [u8],
    idempotency_header: String,
}

struct RequestFields<'a> {
    method: &'a str,
    path: &'a str,
    url: &'a str,
    query: &'a BTreeMap<String, Vec<String>>,
    headers: &'a BTreeMap<String, String>,
    body: &'a str,
    idempotency_key_header: &'a str,
}

impl<'a> RequestPlan<'a> {
    pub(crate) fn from_input(
        input: &'a SendRequestInput,
        api_base: &Url,
        limit: usize,
    ) -> Result<Self, ValidationError> {
        Self::build(
            RequestFields {
                method: &input.method,
                path: &input.path,
                url: &input.url,
                query: &input.query,
                headers: &input.headers,
                body: &input.body,
                idempotency_key_header: &input.idempotency_key_header,
            },
            api_base,
            limit,
        )
    }

    pub(crate) fn from_post(
        input: &'a PostNonIdempotentInput,
        api_base: &Url,
        limit: usize,
    ) -> Result<Self, ValidationError> {
        Self::build(
            RequestFields {
                method: "POST",
                path: &input.path,
                url: &input.url,
                query: &input.query,
                headers: &input.headers,
                body: &input.body,
                idempotency_key_header: "",
            },
            api_base,
            limit,
        )
    }

    fn build(
        input: RequestFields<'a>,
        api_base: &Url,
        limit: usize,
    ) -> Result<Self, ValidationError> {
        let method = input.method.trim().to_ascii_uppercase();
        let method = if method.is_empty() {
            "GET".into()
        } else {
            method
        };
        if !matches!(
            method.as_str(),
            "GET" | "HEAD" | "OPTIONS" | "POST" | "PUT" | "PATCH" | "DELETE"
        ) {
            return Err(ValidationError::new("Unsupported OAuth API HTTP method"));
        }
        let url = resolve_target(api_base, &input)?;
        let mut headers = BTreeMap::new();
        for (name, value) in input.headers {
            let name = header_name(name)?;
            if value.len() > 8192
                || value
                    .bytes()
                    .any(|byte| byte != b'\t' && !(b' '..=b'~').contains(&byte))
            {
                return Err(ValidationError::new("Invalid OAuth API header value"));
            }
            if headers
                .insert(name, value.trim_matches([' ', '\t']).to_owned())
                .is_some()
            {
                return Err(ValidationError::new("Duplicate OAuth API header"));
            }
        }
        let body = input.body.as_bytes();
        if !body.is_empty() {
            if body.len() > limit || matches!(method.as_str(), "GET" | "HEAD") {
                return Err(ValidationError::new(
                    "OAuth API request body is disallowed or too large",
                ));
            }
            if headers.get("Content-Type").is_none_or(String::is_empty) {
                headers.insert("Content-Type".into(), "application/json".into());
            }
        }
        let idempotency_header = if input.idempotency_key_header.is_empty() {
            String::new()
        } else {
            header_name(input.idempotency_key_header)?
        };
        Ok(Self {
            method,
            url,
            headers,
            body,
            idempotency_header,
        })
    }

    pub(crate) fn is_write(&self) -> bool {
        !matches!(self.method.as_str(), "GET" | "HEAD" | "OPTIONS")
    }

    pub(crate) fn request(
        &self,
        call: &Call<'_>,
        credentials: &Credentials,
    ) -> ProviderHttpRequest {
        let mut request = ProviderHttpRequest::new(self.method.clone(), self.url.as_str())
            .body(self.body.to_vec());
        request.headers.extend(
            self.headers
                .iter()
                .filter(|(name, value)| {
                    *name != &self.idempotency_header
                        && !(name.as_str() == "User-Agent" && value.is_empty())
                })
                .map(|(name, value)| (name.clone(), value.clone())),
        );
        if self.headers.get("User-Agent").is_none_or(String::is_empty)
            && self.idempotency_header != "User-Agent"
        {
            request = request.header("User-Agent", USER_AGENT);
        }
        request = request.header(
            "Authorization",
            format!("Bearer {}", credentials.access_token.reveal()),
        );
        if !self.idempotency_header.is_empty() {
            request = request.header(&self.idempotency_header, call.idempotency_key.as_str());
        }
        request
    }
}

fn resolve_target(base: &Url, input: &RequestFields<'_>) -> Result<Url, ValidationError> {
    if input.path.is_empty() == input.url.is_empty() {
        return Err(ValidationError::new(
            "Provide exactly one OAuth API path or URL",
        ));
    }
    let raw_url = if input.path.is_empty() {
        input.url.to_owned()
    } else {
        let path = input.path;
        if !printable_url(path)
            || !path.starts_with('/')
            || path.starts_with("//")
            || path.contains('?')
            || !has_valid_escapes(path)
            || percent_decode_str(path)
                .decode_utf8_lossy()
                .split('/')
                .any(|part| part == "..")
        {
            return Err(ValidationError::new("Invalid OAuth API path"));
        }
        format!("{}{path}", base.as_str().trim_end_matches('/'))
    };
    let mut target = http_url(&raw_url)?;
    if target.origin() != base.origin() {
        return Err(ValidationError::new(
            "Request must use the connection API origin",
        ));
    }
    if !input.query.is_empty() {
        let mut query = BTreeMap::<String, Vec<String>>::new();
        for pair in target.query().unwrap_or("").split('&') {
            if pair.contains(';') || !has_valid_escapes(pair) {
                continue;
            }
            for (name, value) in form_urlencoded::parse(pair.as_bytes()) {
                query
                    .entry(name.into_owned())
                    .or_default()
                    .push(value.into_owned());
            }
        }
        for (name, values) in input.query {
            if name.is_empty() {
                return Err(ValidationError::new(
                    "OAuth API query parameter name is empty",
                ));
            }
            if !values.is_empty() {
                query
                    .entry(name.clone())
                    .or_default()
                    .extend(values.iter().cloned());
            }
        }
        let encoded = encode_query_values(&query);
        target.set_query((!encoded.is_empty()).then_some(encoded.as_str()));
    }
    Ok(target)
}

pub(crate) fn http_url(value: &str) -> Result<Url, ValidationError> {
    let invalid = || ValidationError::new("Expected an absolute HTTP URL without user information");
    if !printable_url(value) {
        return Err(invalid());
    }
    let (scheme, rest) = value.split_once("://").ok_or_else(invalid)?;
    let authority = rest.split(['/', '?']).next().unwrap_or_default();
    if !(scheme.eq_ignore_ascii_case("http") || scheme.eq_ignore_ascii_case("https"))
        || authority.is_empty()
        || authority.contains('@')
    {
        return Err(invalid());
    }
    let url = Url::parse(value).map_err(|_| invalid())?;
    if url.host_str().is_none() || !url.username().is_empty() || url.password().is_some() {
        return Err(invalid());
    }
    Ok(url)
}

fn printable_url(value: &str) -> bool {
    value
        .bytes()
        .all(|byte| (b'!'..=b'~').contains(&byte) && !matches!(byte, b'#' | b'\\'))
}

fn has_valid_escapes(value: &str) -> bool {
    let bytes = value.as_bytes();
    bytes.iter().enumerate().all(|(index, byte)| {
        *byte != b'%'
            || bytes
                .get(index + 1..index + 3)
                .is_some_and(|pair| pair.iter().all(u8::is_ascii_hexdigit))
    })
}

fn header_name(value: &str) -> Result<String, ValidationError> {
    let lower = value.to_ascii_lowercase();
    if value.is_empty()
        || !value
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || b"!#$%&'*+.^_`|~-".contains(&byte))
        || matches!(
            lower.as_str(),
            "authorization"
                | "host"
                | "content-length"
                | "transfer-encoding"
                | "connection"
                | "keep-alive"
                | "te"
                | "trailer"
                | "upgrade"
                | "cookie"
                | "expect"
        )
        || lower.starts_with("proxy-")
    {
        return Err(ValidationError::new(
            "Invalid or reserved OAuth API header name",
        ));
    }
    Ok(lower
        .split('-')
        .map(|word| {
            let mut chars = word.chars();
            let mut canonical = chars
                .next()
                .map_or(String::new(), |ch| ch.to_ascii_uppercase().to_string());
            canonical.extend(chars);
            canonical
        })
        .collect::<Vec<_>>()
        .join("-"))
}
