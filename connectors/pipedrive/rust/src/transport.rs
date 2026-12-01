// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::Credentials;
use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::projectconfig::{ConnectionKey, LoadedProject, ProjectConfigError};
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    ResponseHeaders,
};
use sdk::{Call, CredentialProvider, Failure, FailureKind, QueryAttempt, Receipt, ValidationError};
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime};
use url::{Host, Url};

/// API endpoint, request timeout and maximum response size used by a Pipedrive connection.
pub struct Config {
    /// Endpoint for API-token connections. OAuth uses the company endpoint from authorization.
    pub endpoint: String,
    /// Per-request timeout. Defaults to 20 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 1 MiB.
    pub max_response_bytes: usize,
}

impl Default for Config {
    fn default() -> Self {
        Self {
            endpoint: "https://api.pipedrive.com".into(),
            timeout: Duration::from_secs(20),
            max_response_bytes: 1 << 20,
        }
    }
}

/// A Pipedrive API binding. The client resolves private credentials for each Step attempt.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}

impl Client {
    /// Bind an API-token or OAuth project connection and its configured response limit.
    pub fn from_project(
        project: &LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = ConnectionKey::new("pipedrive", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Pipedrive connection is missing")?;
        if entry.provider != "pipedrive" {
            return Err("Pipedrive project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "endpoint" | "maxResponseBytes"
                    if value.as_str() == Some("") || value.is_null() => {}
                "endpoint" => {
                    config.endpoint = value.as_str().ok_or("invalid Pipedrive endpoint")?.into()
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|value| usize::try_from(value).ok())
                        .ok_or("invalid Pipedrive response limit")?
                }
                _ => return Err("unknown Pipedrive setting".into()),
            }
        }
        let credentials =
            crate::credentials::project_credentials(project, key, &entry.auth_method_id)?;
        Ok(Self::new(config, Arc::new(credentials))?)
    }

    /// Construct a client using a redirect-safe transport and renewable credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let default = Config::default();
        let endpoint = if config.endpoint.is_empty() {
            &default.endpoint
        } else {
            &config.endpoint
        };
        let timeout = if config.timeout.is_zero() {
            default.timeout
        } else {
            config.timeout
        };
        let max_response_bytes = if config.max_response_bytes == 0 {
            default.max_response_bytes
        } else {
            config.max_response_bytes
        };
        let api = validate_endpoint(endpoint)?;
        let policy = if is_loopback(&Url::parse(&api).expect("validated endpoint")) {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        Self::with_http_client(
            &api,
            max_response_bytes,
            credentials,
            ProviderHttpClient::new(timeout, policy)?,
        )
    }

    /// Supply the transport used for provider requests and OAuth renewal.
    pub fn with_http_client(
        endpoint: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = validate_endpoint(endpoint)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Pipedrive response limit must be positive",
            ));
        }
        let declaration =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Pipedrive authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Pipedrive",
            &declaration,
            http.clone(),
            Default::default(),
        )?;
        Ok(Self {
            endpoint,
            max_response_bytes,
            credentials,
            http,
            refresh,
        })
    }

    pub(crate) fn get(&self, call: &Call<'_>, path: &str) -> Result<Exchange, Rejection> {
        self.exchange(call, "GET", path, None)
    }

    pub(crate) fn exchange(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
    ) -> Result<Exchange, Rejection> {
        let deadline = Instant::now() + Duration::from_secs(25);
        let mut credentials = self.resolve(call)?;
        self.exchange_with_credentials(call, &mut credentials, method, path, body, deadline)
    }

    pub(crate) fn exchange_with_credentials(
        &self,
        call: &Call<'_>,
        credentials: &mut Credentials,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
        deadline: Instant,
    ) -> Result<Exchange, Rejection> {
        let first = self.exchange_once(credentials, method, path, body, deadline)?;
        if first.status == 401
            && let Some(renewed) = self.renew(call, credentials)
        {
            *credentials = renewed;
            return self.exchange_once(credentials, method, path, body, deadline);
        }
        Ok(first)
    }

    pub(crate) fn resolve(&self, call: &Call<'_>) -> Result<Credentials, Rejection> {
        sdk::resolve_credential(self.credentials.as_ref(), call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error) {
                    Rejection::branch(
                        "providerRejected",
                        FailureKind::Authentication,
                        "Pipedrive authorization must be renewed",
                    )
                } else if matches!(
                    error.downcast_ref::<ProjectConfigError>(),
                    Some(
                        ProjectConfigError::ObjectNotFound
                            | ProjectConfigError::ConnectionNotSelected
                            | ProjectConfigError::BrokerRejected(_)
                    )
                ) {
                    Rejection::branch(
                        "defect",
                        FailureKind::Authentication,
                        "Pipedrive connection credentials are unavailable",
                    )
                } else {
                    Rejection::retry(
                        FailureKind::Availability,
                        "Pipedrive connection credentials are temporarily unavailable",
                        0.0,
                    )
                }
            })
            .and_then(|credentials| {
                if providerhttp::is_header_safe_credential(credentials.token())
                    && match &credentials {
                        Credentials::ApiToken(_) => true,
                        Credentials::OAuth { api_domain, .. } => {
                            validate_endpoint(api_domain).is_ok()
                        }
                    }
                {
                    Ok(credentials)
                } else {
                    Err(Rejection::branch(
                        "defect",
                        FailureKind::Authentication,
                        "Pipedrive connection credentials are invalid",
                    ))
                }
            })
    }

    pub(crate) fn renew(&self, call: &Call<'_>, prior: &Credentials) -> Option<Credentials> {
        if !matches!(prior, Credentials::OAuth { .. }) {
            return None;
        }
        let renewed =
            sdk::resolve_credential_after_rejection(self.credentials.as_ref(), call, &self.refresh)
                .ok()?;
        match &renewed {
            Credentials::OAuth { api_domain, .. }
                if renewed.token() != prior.token()
                    && providerhttp::is_header_safe_credential(renewed.token())
                    && validate_endpoint(api_domain).is_ok() =>
            {
                Some(renewed)
            }
            _ => None,
        }
    }

    pub(crate) fn exchange_once(
        &self,
        credentials: &Credentials,
        method: &str,
        path: &str,
        body: Option<&[u8]>,
        deadline: Instant,
    ) -> Result<Exchange, Rejection> {
        let auth_defect = || {
            Rejection::branch(
                "defect",
                FailureKind::Authentication,
                "Pipedrive connection credentials are invalid",
            )
        };
        let token = credentials.token();
        if !providerhttp::is_header_safe_credential(token) {
            return Err(auth_defect());
        }
        let (endpoint, header, credential) = match credentials {
            Credentials::ApiToken(_) => (self.endpoint.clone(), "X-Api-Token", token.to_owned()),
            Credentials::OAuth { api_domain, .. } => (
                validate_endpoint(api_domain).map_err(|_| auth_defect())?,
                "Authorization",
                format!("Bearer {token}"),
            ),
        };
        let mut request = ProviderHttpRequest::new(method, format!("{endpoint}{path}"))
            .header("Accept", "application/json")
            .header(header, credential);
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        let (status, headers, body, read_failure) = match self
            .http
            .send_traced_before(&request, deadline)
        {
            Ok(mut response) => {
                let status = response.status();
                let headers = response.headers().clone();
                let successful = (200..300).contains(&status);
                let limit = if successful {
                    self.max_response_bytes
                } else {
                    providerhttp::MAX_ERROR_BODY_BYTES
                };
                let (body, failure) = match providerhttp::read_bounded_body(&mut response, limit) {
                    Ok(body) if successful && contains_credential(&body, token) => (
                        Vec::new(),
                        Some(Rejection::branch(
                            "invalidResponse",
                            FailureKind::Protocol,
                            "Pipedrive response reflected the connection credential",
                        )),
                    ),
                    Ok(body) => (body, None),
                    Err(ProviderHttpError::BodyTooLarge(_)) if !successful => (Vec::new(), None),
                    Err(ProviderHttpError::BodyTooLarge(_)) => (
                        Vec::new(),
                        Some(Rejection::branch(
                            "invalidResponse",
                            FailureKind::ResponseTooLarge,
                            "Pipedrive response exceeded the configured limit",
                        )),
                    ),
                    Err(_) => (Vec::new(), Some(transport_failure())),
                };
                (status, headers, body, failure)
            }
            Err(error) if error.is_provably_not_sent() => return Err(Rejection::NotSent),
            Err(ProviderHttpError::Transport(error)) if error.status.is_some() => (
                error.status.unwrap_or_default(),
                error.headers.unwrap_or_default(),
                Vec::new(),
                Some(transport_failure()),
            ),
            Err(_) => return Err(transport_failure()),
        };
        let provider_request_id = headers
            .get("X-Correlation-Id")
            .filter(|id| {
                id.len() <= 64
                    && id.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'-')
                    && !id.contains(token)
            })
            .unwrap_or_default()
            .to_owned();
        Ok(Exchange {
            status,
            headers,
            body,
            provider_request_id,
            read_failure,
        })
    }
}

pub(crate) struct Exchange {
    pub(crate) status: u16,
    headers: ResponseHeaders,
    pub(crate) body: Vec<u8>,
    provider_request_id: String,
    read_failure: Option<Rejection>,
}

impl Exchange {
    pub(crate) fn rejection(&self, has_not_found: bool) -> Option<Rejection> {
        if let Some(failure) = &self.read_failure {
            return Some(failure.clone());
        }
        let header = |name| self.headers.get(name).unwrap_or("").trim();
        let retry_after = providerhttp::parse_retry_after(header("Retry-After"), SystemTime::now());
        let kind = match self.status {
            200..=299 => return None,
            429 if header("X-Daily-Ratelimit-Token-Remaining")
                .parse::<i64>()
                .is_ok_and(|count| count <= 0) =>
            {
                FailureKind::QuotaExhausted
            }
            429 => {
                let burst = header("X-Ratelimit-Reset")
                    .parse::<f64>()
                    .ok()
                    .filter(|value| value.is_finite())
                    .unwrap_or(2.0)
                    .clamp(2.0, 10.0);
                return Some(Rejection::retry(
                    FailureKind::RateLimit,
                    "Pipedrive burst rate limit rejected the request",
                    retry_after.max(burst),
                ));
            }
            408 | 409 | 500 | 502.. => {
                return Some(Rejection::retry(
                    FailureKind::Availability,
                    "Pipedrive is temporarily unavailable",
                    retry_after,
                ));
            }
            401 => FailureKind::Authentication,
            403 => FailureKind::Authorization,
            404 => FailureKind::NotFound,
            400 | 422 => FailureKind::Validation,
            300..=399 => FailureKind::Protocol,
            _ => FailureKind::ProviderRejection,
        };
        let branch = if has_not_found && self.status == 404 {
            "notFound"
        } else {
            "providerRejected"
        };
        Some(Rejection::branch(
            branch,
            kind,
            format!("Pipedrive rejected HTTP {}", self.status),
        ))
    }

    pub(crate) fn receipt(&self, object_id: &str) -> Receipt {
        Receipt {
            provider_object_id: object_id.into(),
            provider_request_id: self.provider_request_id.clone(),
            ..Receipt::default()
        }
    }
}

#[derive(Clone)]
pub(crate) enum Rejection {
    NotSent,
    Branch(&'static str, FailureKind, String),
    Retry(FailureKind, &'static str, f64),
}

impl Rejection {
    pub(crate) fn branch(
        branch: &'static str,
        kind: FailureKind,
        message: impl Into<String>,
    ) -> Self {
        Self::Branch(branch, kind, message.into())
    }

    fn retry(kind: FailureKind, message: &'static str, delay: f64) -> Self {
        Self::Retry(kind, message, delay)
    }

    pub(crate) fn attempt<T: Default>(self, operation: &str, receipt: Receipt) -> QueryAttempt<T> {
        match self {
            Self::Branch(branch, kind, message) => QueryAttempt::branch(
                branch,
                T::default(),
                receipt,
                Some(Failure::new(kind, "pipedrive", operation, message)),
            ),
            Self::NotSent => transport_failure().attempt(operation, receipt),
            Self::Retry(kind, message, delay) => {
                QueryAttempt::retry(Failure::new(kind, "pipedrive", operation, message), delay)
            }
        }
    }
}

fn transport_failure() -> Rejection {
    Rejection::retry(FailureKind::Transport, "Pipedrive request failed", 0.0)
}

fn validate_endpoint(endpoint: &str) -> Result<String, ValidationError> {
    let endpoint = providerhttp::validate_base_url(endpoint)?;
    let invalid = || ValidationError::new("Pipedrive endpoint must be a pipedrive.com origin");
    let url = Url::parse(&endpoint).map_err(|_| invalid())?;
    let valid_host = url
        .host_str()
        .is_some_and(|host| host == "pipedrive.com" || host.ends_with(".pipedrive.com"))
        || is_loopback(&url);
    let authority = endpoint
        .split_once("://")
        .map(|(_, authority)| authority)
        .unwrap_or_default();
    if !valid_host || authority.contains('/') || authority.contains('\\') {
        return Err(invalid());
    }
    Ok(endpoint)
}

fn is_loopback(url: &Url) -> bool {
    match url.host() {
        Some(Host::Domain("localhost")) => true,
        Some(Host::Ipv4(address)) => address.is_loopback(),
        Some(Host::Ipv6(address)) => address.is_loopback(),
        _ => false,
    }
}

fn contains_credential(mut body: &[u8], token: &str) -> bool {
    if body
        .windows(token.len())
        .any(|window| window == token.as_bytes())
    {
        return true;
    }
    if !body.contains(&b'\\') {
        return false;
    }
    while let Some(start) = body.iter().position(|&byte| byte == b'"') {
        let mut strings =
            serde_json::Deserializer::from_slice(&body[start..]).into_iter::<String>();
        let Some(Ok(value)) = strings.next() else {
            return false;
        };
        if value.contains(token) {
            return true;
        }
        body = &body[start + strings.byte_offset()..];
    }
    false
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::GetObjectInput;
    use sdk::providerhttp::{ProviderHttpResponse, ProviderHttpTransport};
    use sdk::{CallId, ConnectionRef, OperationRef, Query, Rfc3339NanoTimestamp};
    use serde_json::json;
    use std::io::{Cursor, Write};
    use std::sync::atomic::{AtomicUsize, Ordering};

    struct Renewal(AtomicUsize);

    impl ProviderHttpTransport for Renewal {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let header = |name: &str| {
                request
                    .headers
                    .iter()
                    .find(|(key, _)| key.eq_ignore_ascii_case(name))
                    .map(|(_, value)| value.as_str())
            };
            let (status, body) = match self.0.fetch_add(1, Ordering::SeqCst) {
                0 => {
                    assert_eq!(
                        (&*request.method, &*request.url),
                        ("POST", "https://oauth.pipedrive.com/oauth/token")
                    );
                    assert_eq!(
                        header("Authorization"),
                        Some("Basic dGVzdC1jbGllbnQ6dGVzdC1zZWNyZXQ=")
                    );
                    assert_eq!(
                        form_urlencoded::parse(&request.body)
                            .collect::<std::collections::BTreeMap<_, _>>(),
                        [
                            ("grant_type".into(), "refresh_token".into()),
                            ("refresh_token".into(), "synthetic-refresh".into())
                        ]
                        .into()
                    );
                    (
                        200,
                        r#"{"access_token":"synthetic-new-access","token_type":"Bearer","expires_in":3600,"api_domain":"https://new.pipedrive.com","scope":"base deals:full contacts:full"}"#,
                    )
                }
                1 => {
                    assert_eq!(
                        (&*request.method, &*request.url),
                        ("GET", "https://new.pipedrive.com/api/v2/persons/42")
                    );
                    assert_eq!(header("Authorization"), Some("Bearer synthetic-new-access"));
                    (200, r#"{"success":true,"data":{"id":42,"name":"Example"}}"#)
                }
                _ => panic!("unexpected Pipedrive exchange"),
            };
            Ok(ProviderHttpResponse::new(
                status,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(body.as_bytes())),
            ))
        }
    }

    #[test]
    fn expired_oauth_renews_and_persists_company_endpoint() -> Result<(), Box<dyn std::error::Error>>
    {
        let mut connection = tempfile::NamedTempFile::new()?;
        let expiry =
            Rfc3339NanoTimestamp::from_system_time_utc(SystemTime::now() - Duration::from_secs(60));
        connection.write_all(&serde_json::to_vec(&json!({
            "schemaVersion": "connectors.dex.dev/local-connections/v1alpha1",
            "connections": [{
                "connectorId": "pipedrive",
                "connectionName": "pipedrive",
                "modulePath": "github.com/superdurable/dex-connectors-library/connectors/pipedrive/go",
                "provider": "pipedrive",
                "authMethodId": "pipedrive-oauth",
                "configuration": {},
                "credentialExpiresAt": expiry,
                "credentials": {
                    "auth_method": "pipedrive-oauth",
                    "oauth_client_id": "test-client",
                    "oauth_client_secret": "test-secret",
                    "access_token": "synthetic-old-access",
                    "refresh_token": "synthetic-refresh",
                    "api_domain": "https://old.pipedrive.com"
                }
            }]
        }))?)?;
        let project = sdk::projectconfig::load_dex_web_project(connection.path())?;
        let original = Client::from_project(&project, "pipedrive")?;
        let renewal = Arc::new(Renewal(AtomicUsize::new(0)));
        let http = ProviderHttpClient::with_transport(renewal.clone(), Duration::from_secs(20))?;
        let client = Arc::new(Client::with_http_client(
            &original.endpoint,
            original.max_response_bytes,
            original.credentials,
            http,
        )?);
        let call = Call::new(
            CallId::new("3dc11737-6ae9-4d24-aa57-538b114e0124"),
            ConnectionRef::new("pipedrive", "pipedrive"),
            OperationRef::new("pipedrive", "getObject"),
        )?;
        let result = client.get_object().invoke(
            &call,
            &GetObjectInput {
                object_type: "persons".into(),
                object_id: "42".into(),
            },
        );
        let QueryAttempt::Branch { branch, value, .. } = result else {
            panic!("Pipedrive OAuth read did not complete");
        };
        assert_eq!(branch, "found");
        assert_eq!(value.id, "42");
        assert_eq!(renewal.0.load(Ordering::SeqCst), 2);
        let stored: serde_json::Value = serde_json::from_slice(&std::fs::read(connection.path())?)?;
        let stored = &stored["connections"][0]["credentials"];
        assert_eq!(stored["api_domain"], "https://new.pipedrive.com");
        assert_eq!(stored["refresh_token"], "synthetic-refresh");
        Ok(())
    }

    #[test]
    fn endpoint_and_escaped_reflection_are_validated() {
        assert!(validate_endpoint("https://acme.pipedrive.com").is_ok());
        assert!(validate_endpoint("http://127.0.0.1:8080").is_ok());
        for origin in [
            "https://pipedrive.com.example.org",
            "https://example.org/../pipedrive.com",
            "https://example.org@pipedrive.com",
            "https://pipedrive.com/extra",
            "https://pipedrive.com\\@example.org",
        ] {
            assert!(validate_endpoint(origin).is_err());
        }
        assert!(contains_credential(br#"{"field":"s\u0065cret"}"#, "secret"));
    }
}
