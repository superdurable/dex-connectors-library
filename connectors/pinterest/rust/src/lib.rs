// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Pinterest board, section, and Pin queries for Dex Flows.
mod credentials;
#[rustfmt::skip]
mod generated_definitions;
mod resources;
pub use credentials::{Credentials, project_credentials};
pub use resources::*;
use resources::{
    decode_board, decode_boards, decode_pin, decode_pins, decode_sections, page_path, valid_id,
};

use dex_connectors_sdk as sdk;
use sdk::oauthtoken::ManifestCredentialRefreshDriver;
use sdk::providerhttp::{
    self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
};
use sdk::{
    Call, CredentialProvider, Failure, FailureKind, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use std::sync::Arc;
use std::time::{Duration, SystemTime};

/// Endpoint, per-request timeout and maximum body size used by Pinterest queries.
pub struct Config {
    /// Pinterest API root before /v5. HTTP is supported only for loopback tests.
    pub base_url: String,
    /// Maximum duration per API read. Defaults to 15 seconds.
    pub timeout: Duration,
    /// Maximum bytes in a successful response. Defaults to 2 MiB.
    pub max_response_bytes: usize,
}
impl Default for Config {
    fn default() -> Self {
        Self {
            base_url: "https://api.pinterest.com".into(),
            timeout: Duration::from_secs(15),
            max_response_bytes: 2 << 20,
        }
    }
}
/// A validated Pinterest API binding, shared by its operations. Construction performs no network I/O.
pub struct Client {
    endpoint: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    refresh: ManifestCredentialRefreshDriver<Credentials>,
}
impl Client {
    /// Bind a Dex Web project connection, including its API settings and coordinated token renewal.
    pub fn from_project(
        project: &sdk::projectconfig::LoadedProject,
        connection_name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let key = sdk::projectconfig::ConnectionKey::new("pinterest", connection_name);
        let entry = project
            .connection_configuration(&key)
            .ok_or("Pinterest connection is missing")?;
        if entry.provider != "pinterest" {
            return Err("Pinterest project connection provider differs".into());
        }
        let mut config = Config::default();
        for (name, value) in entry.configuration.to_json_object()? {
            match name.as_str() {
                "baseUrl" | "timeout" | "maxResponseBytes" if value.as_str() == Some("") => {}
                "baseUrl" => {
                    config.base_url = value
                        .as_str()
                        .ok_or("invalid Pinterest API URL setting")?
                        .into()
                }
                "timeout" => {
                    config.timeout = Duration::from_nanos(
                        value
                            .as_i64()
                            .filter(|n| *n >= 0)
                            .ok_or("invalid Pinterest timeout setting")?
                            as u64,
                    )
                }
                "maxResponseBytes" => {
                    config.max_response_bytes = value
                        .as_u64()
                        .and_then(|n| usize::try_from(n).ok())
                        .ok_or("invalid Pinterest response size setting")?
                }
                _ => return Err("unknown Pinterest setting".into()),
            }
        }
        Ok(Self::new(
            config,
            Arc::new(project_credentials(project, connection_name)?),
        )?)
    }
    /// Construct a client with a redirect-safe transport and renewable credentials.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let defaults = Config::default();
        let policy = if config
            .base_url
            .get(..7)
            .is_some_and(|scheme| scheme.eq_ignore_ascii_case("http://"))
        {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let http = ProviderHttpClient::new(
            if config.timeout.is_zero() {
                defaults.timeout
            } else {
                config.timeout
            },
            policy,
        )?;
        Self::with_http_client(
            if config.base_url.is_empty() {
                &defaults.base_url
            } else {
                &config.base_url
            },
            if config.max_response_bytes == 0 {
                defaults.max_response_bytes
            } else {
                config.max_response_bytes
            },
            credentials,
            http,
        )
    }
    /// Supply the transport used for both token exchanges and bounded Pinterest API reads.
    pub fn with_http_client(
        base_url: &str,
        max_response_bytes: usize,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
    ) -> Result<Self, ValidationError> {
        let endpoint = providerhttp::validate_base_url(base_url)?;
        if max_response_bytes == 0 {
            return Err(ValidationError::new(
                "Pinterest response size limit must be positive",
            ));
        }
        let declaration =
            serde_json::from_str(include_str!("generated_refresh_authorization.json"))
                .expect("generated Pinterest authorization");
        let refresh = ManifestCredentialRefreshDriver::new(
            "Pinterest",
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
    /// Bind the getBoard Query to this client.
    pub fn get_board(self: &Arc<Self>) -> GetBoardOperation {
        GetBoardOperation(self.clone())
    }
    /// Bind the getPin Query to this client.
    pub fn get_pin(self: &Arc<Self>) -> GetPinOperation {
        GetPinOperation(self.clone())
    }
    /// Bind the listBoards Query to this client.
    pub fn list_boards(self: &Arc<Self>) -> ListBoardsOperation {
        ListBoardsOperation(self.clone())
    }
    /// Bind the listBoardPins Query to this client.
    pub fn list_board_pins(self: &Arc<Self>) -> ListBoardPinsOperation {
        ListBoardPinsOperation(self.clone())
    }
    /// Bind the listBoardSections Query to this client.
    pub fn list_board_sections(self: &Arc<Self>) -> ListBoardSectionsOperation {
        ListBoardSectionsOperation(self.clone())
    }
    /// Bind the listBoardSectionPins Query to this client.
    pub fn list_board_section_pins(self: &Arc<Self>) -> ListBoardSectionPinsOperation {
        ListBoardSectionPinsOperation(self.clone())
    }
    /// Bind the listPins Query to this client.
    pub fn list_pins(self: &Arc<Self>) -> ListPinsOperation {
        ListPinsOperation(self.clone())
    }
    fn request<Output: Default>(
        &self,
        call: &Call<'_>,
        suffix: &str,
        operation: &str,
    ) -> Result<serde_json::Value, Box<QueryAttempt<Output>>> {
        let failure = |kind, message| Failure::new(kind, "pinterest", operation, message);
        let branch = |id, kind, message| {
            Box::new(QueryAttempt::branch(
                id,
                Output::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            ))
        };
        let retry =
            |kind, message, delay| Box::new(QueryAttempt::retry(failure(kind, message), delay));
        let credentials = sdk::resolve_credential(&*self.credentials, call, &self.refresh)
            .map_err(|error| {
                if sdk::is_reauthorization_required(&*error) {
                    branch(
                        "defect",
                        FailureKind::Authentication,
                        "Pinterest connection needs authorization",
                    )
                } else {
                    retry(
                        FailureKind::Transport,
                        "Pinterest credential refresh failed",
                        0.0,
                    )
                }
            })?;
        let token = credentials.access_token.reveal();
        if credentials.client_id.is_empty()
            || token.is_empty()
            || !providerhttp::is_header_safe_credential(token)
        {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "Pinterest access token is unavailable",
            ));
        }
        let request = ProviderHttpRequest::new("GET", format!("{}/v5{}", self.endpoint, suffix))
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"));
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| retry(FailureKind::Transport, "Pinterest request failed", 0.0))?;
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        if body.as_ref().is_ok_and(|document| {
            document
                .windows(token.len())
                .any(|part| part == token.as_bytes())
        }) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "provider response contains credential material",
            ));
        }
        match status {
            429 => {
                return Err(retry(
                    FailureKind::RateLimit,
                    "Pinterest rate limited the request",
                    delay,
                ));
            }
            408 | 500.. => {
                return Err(retry(
                    FailureKind::Availability,
                    "Pinterest is temporarily unavailable",
                    delay,
                ));
            }
            404 if matches!(operation, "getBoard" | "getPin") => {
                return Err(branch(
                    "notFound",
                    FailureKind::NotFound,
                    "Pinterest resource was not found",
                ));
            }
            200 => {}
            _ => {
                return Err(Box::new(QueryAttempt::branch(
                    "providerRejected",
                    Output::default(),
                    Receipt::default(),
                    Some(Failure::new(
                        FailureKind::ProviderRejection,
                        "pinterest",
                        operation,
                        format!("Pinterest rejected HTTP {status}"),
                    )),
                )));
            }
        }
        let bytes = body.map_err(|error| match error {
            ProviderHttpError::BodyTooLarge(_) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Pinterest response exceeded the configured limit",
            ),
            _ => retry(
                FailureKind::Transport,
                "Pinterest response was interrupted",
                0.0,
            ),
        })?;
        let document = serde_json::from_slice(&bytes).map_err(|_| {
            branch(
                "invalidResponse",
                FailureKind::Protocol,
                "invalid Pinterest JSON",
            )
        })?;
        if credentials.contains_secret(&document) {
            return Err(branch(
                "defect",
                FailureKind::Authentication,
                "provider response contains credential material",
            ));
        }
        Ok(document)
    }
}
fn rejected<Output: Default>(
    operation: &str,
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<Output> {
    QueryAttempt::branch(
        branch,
        Output::default(),
        Receipt::default(),
        Some(Failure::new(kind, "pinterest", operation, message)),
    )
}
fn read_resource<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    branch: &str,
    path: Option<String>,
    decode: impl FnOnce(&serde_json::Value) -> Option<O>,
) -> QueryAttempt<O> {
    let Some(path) = path else {
        return rejected(
            operation,
            "defect",
            FailureKind::Validation,
            "invalid Pinterest query input",
        );
    };
    match client.request(call, &path, operation) {
        Err(attempt) => *attempt,
        Ok(document) => match decode(&document) {
            Some(value) => QueryAttempt::branch(branch, value, Receipt::default(), None),
            None => rejected(
                operation,
                "invalidResponse",
                FailureKind::Protocol,
                "invalid Pinterest response",
            ),
        },
    }
}
/// Read Pinterest resources through the getBoard Query.
pub struct GetBoardOperation(Arc<Client>);
impl Query for GetBoardOperation {
    type Input = GetBoardInput;
    type Output = Board;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetBoard::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_id(&input.board_id) {
            Some(format!("/boards/{}", input.board_id))
        } else {
            None
        };
        read_resource(&self.0, call, "getBoard", "found", path, decode_board)
    }
}
/// Bind the getBoard Query to its Pinterest connection and branch targets.
pub fn new_get_board_step<I>(
    config: QueryStepConfig<I, GetBoardOperation>,
) -> Result<QueryStep<I, GetBoardOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the getPin Query.
pub struct GetPinOperation(Arc<Client>);
impl Query for GetPinOperation {
    type Input = GetPinInput;
    type Output = Pin;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPin::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_id(&input.pin_id) {
            Some(format!("/pins/{}", input.pin_id))
        } else {
            None
        };
        read_resource(&self.0, call, "getPin", "found", path, decode_pin)
    }
}
/// Bind the getPin Query to its Pinterest connection and branch targets.
pub fn new_get_pin_step<I>(
    config: QueryStepConfig<I, GetPinOperation>,
) -> Result<QueryStep<I, GetPinOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the listBoards Query.
pub struct ListBoardsOperation(Arc<Client>);
impl Query for ListBoardsOperation {
    type Input = ListBoardsInput;
    type Output = BoardsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoards::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path("/boards".to_owned(), input.page_size, &input.bookmark);
        read_resource(&self.0, call, "listBoards", "listed", path, |document| {
            decode_boards(document, input.page_size)
        })
    }
}
/// Bind the listBoards Query to its Pinterest connection and branch targets.
pub fn new_list_boards_step<I>(
    config: QueryStepConfig<I, ListBoardsOperation>,
) -> Result<QueryStep<I, ListBoardsOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the listBoardPins Query.
pub struct ListBoardPinsOperation(Arc<Client>);
impl Query for ListBoardPinsOperation {
    type Input = ListBoardPinsInput;
    type Output = PinsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoardPins::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_id(&input.board_id) {
            page_path(
                format!("/boards/{}/pins", input.board_id),
                input.page_size,
                &input.bookmark,
            )
        } else {
            None
        };
        read_resource(&self.0, call, "listBoardPins", "listed", path, |document| {
            decode_pins(document, input.page_size)
        })
    }
}
/// Bind the listBoardPins Query to its Pinterest connection and branch targets.
pub fn new_list_board_pins_step<I>(
    config: QueryStepConfig<I, ListBoardPinsOperation>,
) -> Result<QueryStep<I, ListBoardPinsOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the listBoardSections Query.
pub struct ListBoardSectionsOperation(Arc<Client>);
impl Query for ListBoardSectionsOperation {
    type Input = ListBoardSectionsInput;
    type Output = BoardSectionsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoardSections::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_id(&input.board_id) {
            page_path(
                format!("/boards/{}/sections", input.board_id),
                input.page_size,
                &input.bookmark,
            )
        } else {
            None
        };
        read_resource(
            &self.0,
            call,
            "listBoardSections",
            "listed",
            path,
            |document| decode_sections(document, input.page_size),
        )
    }
}
/// Bind the listBoardSections Query to its Pinterest connection and branch targets.
pub fn new_list_board_sections_step<I>(
    config: QueryStepConfig<I, ListBoardSectionsOperation>,
) -> Result<QueryStep<I, ListBoardSectionsOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the listBoardSectionPins Query.
pub struct ListBoardSectionPinsOperation(Arc<Client>);
impl Query for ListBoardSectionPinsOperation {
    type Input = ListBoardSectionPinsInput;
    type Output = PinsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListBoardSectionPins::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = if valid_id(&input.board_id) && valid_id(&input.section_id) {
            page_path(
                format!(
                    "/boards/{}/sections/{}/pins",
                    input.board_id, input.section_id
                ),
                input.page_size,
                &input.bookmark,
            )
        } else {
            None
        };
        read_resource(
            &self.0,
            call,
            "listBoardSectionPins",
            "listed",
            path,
            |document| decode_pins(document, input.page_size),
        )
    }
}
/// Bind the listBoardSectionPins Query to its Pinterest connection and branch targets.
pub fn new_list_board_section_pins_step<I>(
    config: QueryStepConfig<I, ListBoardSectionPinsOperation>,
) -> Result<QueryStep<I, ListBoardSectionPinsOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
/// Read Pinterest resources through the listPins Query.
pub struct ListPinsOperation(Arc<Client>);
impl Query for ListPinsOperation {
    type Input = ListPinsInput;
    type Output = PinsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPins::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let path = page_path("/pins".to_owned(), input.page_size, &input.bookmark);
        read_resource(&self.0, call, "listPins", "listed", path, |document| {
            decode_pins(document, input.page_size)
        })
    }
}
/// Bind the listPins Query to its Pinterest connection and branch targets.
pub fn new_list_pins_step<I>(
    config: QueryStepConfig<I, ListPinsOperation>,
) -> Result<QueryStep<I, ListPinsOperation>, ValidationError> {
    if config.connection.provider != "pinterest" {
        return Err(ValidationError::new("Pinterest connection required"));
    }
    QueryStep::new(config)
}
