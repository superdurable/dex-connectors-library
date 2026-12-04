// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Read the Halo post catalog from a Dex Query Step.

#[rustfmt::skip]
mod generated_definitions;
mod provider_fields;
use provider_fields::BalanceFields as WireFields;

use std::sync::Arc;
use std::time::{Duration, SystemTime};

use dex_connectors_sdk as sdk;
use sdk::providerhttp::{
    AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest, parse_retry_after,
    read_bounded_body,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, SecretString, ValidationError,
};
use serde::{Deserialize, Serialize};

/// Select one post page.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPostsInput {
    /// page is the one-based article page number.
    pub page: i64,
    /// pageSize is the number of articles requested, from 1 to 100.
    pub page_size: i64,
}
/// One page of post metadata.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListPostsOutput {
    /// posts are the returned articles in provider order.
    pub posts: Vec<PostSummary>,
    /// nextPage is the next one-based page number, or zero if the page is terminal.
    pub next_page: i64,
}
/// Metadata for one post.
#[derive(Clone, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct PostSummary {
    /// name is the stable Halo metadata name.
    pub name: String,
    /// title is the article title.
    pub title: String,
    /// slug is the article URL slug.
    pub slug: String,
    /// published reports whether the article is published.
    pub published: bool,
    /// visibility is PUBLIC, INTERNAL, or PRIVATE.
    pub visibility: String,
}
/// Settings for a single provider request.
pub struct Config {
    /// Required deployment origin without a path.
    pub base_url: String,
    /// Timeout per attempt. Uses the manifest default.
    pub timeout: Duration,
    /// Maximum response size in bytes. Uses the manifest default.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: String::new(),
            timeout: Duration::from_secs(10),
            max_response_bytes: 2097152,
        }
    }
}

/// Credentials resolved from the logical connection for each request.
pub type Credentials = SecretString;
/// Bound post query. Construct once and share the HTTP client across calls.
pub struct ListPostsOperation {
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    endpoint: String,
    max_response_bytes: usize,
}

impl ListPostsOperation {
    /// Bind a Dex Web project connection, including its API settings and per-call credential resolution.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("fit2cloud", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Halo connection is missing")?;
        if entry.provider != "fit2cloud" {
            return Err("Halo project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value.as_str().ok_or("invalid Halo API URL setting")?.into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Halo timeout setting")? as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Halo response size setting")?
                }
                _ => return Err("unknown Halo setting".into()),
            }
        }
        let provider = sdk::projectconfig::ProjectCredentialProvider::new(
            project.connections().clone(),
            key,
            Arc::new(|fields| {
                if fields.len() != 1 {
                    return Err("Invalid Halo credential fields".into());
                }
                fields
                    .get("api_key")
                    .and_then(serde_json::Value::as_str)
                    .filter(|value| !value.is_empty())
                    .map(Credentials::new)
                    .ok_or_else(|| "Missing Halo API token".into())
            }),
            None,
        )?;
        Ok(Self::new(config, Arc::new(provider))?)
    }

    /// Construct a bounded, redirect-safe transport without contacting the provider.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let mut config = config;
        let defaults = Config::default();
        if config.timeout.is_zero() {
            config.timeout = defaults.timeout;
        }
        if config.max_response_bytes == 0 {
            config.max_response_bytes = defaults.max_response_bytes;
        }
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(config.timeout, policy)?;
        Self::with_base_url(
            credentials,
            http,
            config.max_response_bytes,
            &config.base_url,
        )
    }

    /// Bind the deployment origin, a caller-supplied transport and a positive byte limit.
    pub fn with_base_url(
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        max_response_bytes: usize,
        base_url: &str,
    ) -> Result<Self, ValidationError> {
        let origin = sdk::providerhttp::validate_base_url(base_url)?;
        if origin
            .split_once("://")
            .is_none_or(|(_, authority)| authority.contains('/'))
        {
            return Err(ValidationError::new(
                "Halo requires a deployment origin without a path",
            ));
        }
        let endpoint = origin;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Halo response size limit must be positive",
            ));
        }
        Ok(Self {
            credentials,
            endpoint,
            http,
            max_response_bytes,
        })
    }
}

impl Query for ListPostsOperation {
    type Input = ListPostsInput;
    type Output = ListPostsOutput;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPosts::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let token = match self.credentials.resolve(call) {
            Ok(token) if valid_key(token.reveal()) => token,
            _ => {
                return rejected(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid Halo API token",
                );
            }
        };
        let page = if input.page == 0 { 1 } else { input.page };
        let size = if input.page_size == 0 {
            20
        } else {
            input.page_size
        };
        if !(1..=50000).contains(&page) || !(1..=100).contains(&size) {
            return rejected("defect", FailureKind::Validation, "Invalid Halo pagination");
        }
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/apis/content.halo.run/v1alpha1/posts?page={page}&size={size}",
                self.endpoint
            ),
        )
        .header("Authorization", format!("Bearer {}", token.reveal()))
        .header("Accept", "application/json");
        self.read_response(&request, page, size)
    }
}
impl ListPostsOperation {
    fn read_response(
        &self,
        request: &ProviderHttpRequest,
        page: i64,
        size: i64,
    ) -> QueryAttempt<ListPostsOutput> {
        let mut response = match self.http.send_traced(request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Availability, "Halo request failed", 0.0),
        };
        let status = response.status();

        if matches!(status, 408 | 429 | 500..) {
            let delay = parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Halo temporarily unavailable",
                delay,
            );
        }
        let body = match read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(ProviderHttpError::BodyTooLarge(_)) => {
                return rejected(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Halo response exceeded the configured limit",
                );
            }
            Err(_) => {
                return retry(FailureKind::Availability, "Halo response interrupted", 0.0);
            }
        };
        if status != 200 {
            return rejected(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
                "Halo rejected the request",
            );
        }
        decode_page(&body, page, size).unwrap_or_else(invalid)
    }
}
/// Bind the post operation to its branch targets and validate the Step configuration.
pub fn new_list_posts_step<Input>(
    config: QueryStepConfig<Input, ListPostsOperation>,
) -> Result<QueryStep<Input, ListPostsOperation>, ValidationError> {
    if config.connection.provider != r"fit2cloud" {
        return Err(ValidationError::new("Halo connection provider is invalid"));
    }
    QueryStep::new(config)
}

fn valid_key(key: &str) -> bool {
    key.starts_with("pat_") && key.len() <= 512 && key.bytes().all(|c| c.is_ascii_graphic())
}
fn invalid() -> QueryAttempt<ListPostsOutput> {
    rejected(
        "invalidResponse",
        FailureKind::Protocol,
        "Invalid Halo response",
    )
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct ProviderPost {
    metadata: Option<Metadata>,
    spec: Option<Specification>,
}
impl TryFrom<WireFields> for ProviderPost {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            metadata: fields.optional("metadata")?,
            spec: fields.optional("spec")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Metadata {
    name: Option<String>,
}
impl TryFrom<WireFields> for Metadata {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            name: fields.optional("name")?,
        })
    }
}
#[derive(Deserialize)]
#[serde(try_from = "WireFields")]
struct Specification {
    title: Option<String>,
    slug: Option<String>,
    publish: Option<bool>,
    visible: Option<String>,
}
impl TryFrom<WireFields> for Specification {
    type Error = serde_json::Error;
    fn try_from(fields: WireFields) -> Result<Self, Self::Error> {
        Ok(Self {
            title: fields.optional("title")?,
            slug: fields.optional("slug")?,
            publish: fields.optional("publish")?,
            visible: fields.optional("visible")?,
        })
    }
}

fn decode_page(body: &[u8], page: i64, size: i64) -> Option<QueryAttempt<ListPostsOutput>> {
    let fields: WireFields = serde_json::from_slice(body).ok()?;
    let rows = fields
        .optional::<Vec<Option<ProviderPost>>>("items")
        .ok()??;
    let has_next = fields.optional::<bool>("hasnext").ok()??;
    if fields.optional::<i64>("page").ok()?? != page
        || fields.optional::<i64>("size").ok()?? != size
        || fields.optional::<i64>("total").ok()?.unwrap_or_default() < 0
        || rows.len() > size as usize
        || (has_next && page == 50000)
    {
        return None;
    }
    let mut posts = Vec::with_capacity(rows.len());
    for post in rows {
        let post = post?;
        let name = post.metadata?.name?;
        let spec = post.spec?;
        let title = spec.title?;
        let slug = spec.slug?;
        let visibility = spec.visible?;
        if name.is_empty()
            || name.len() > 512
            || title.is_empty()
            || title.len() > 1024
            || slug.is_empty()
            || slug.len() > 1024
            || slug.trim() != slug
            || !matches!(visibility.as_str(), "PUBLIC" | "INTERNAL" | "PRIVATE")
        {
            return None;
        }
        posts.push(PostSummary {
            name,
            title,
            slug,
            published: spec.publish.unwrap_or_default(),
            visibility,
        });
    }
    Some(QueryAttempt::branch(
        "listed",
        ListPostsOutput {
            posts,
            next_page: if has_next { page + 1 } else { 0 },
        },
        Receipt::default(),
        None,
    ))
}
fn rejected(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ListPostsOutput> {
    QueryAttempt::branch(
        branch,
        ListPostsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, r"fit2cloud", "listPosts", message)),
    )
}

fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListPostsOutput> {
    QueryAttempt::retry(
        Failure::new(kind, r"fit2cloud", "listPosts", message),
        delay,
    )
}
