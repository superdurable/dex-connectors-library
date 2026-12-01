// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, sync::Arc};

/// Gemini File Search store identity and metadata.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FileSearchStore {
    /// Stable Gemini resource name.
    pub name: String,
    /// User-selected display name.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub display_name: String,
    /// Provider embedding model used for this store.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub embedding_model: String,
    /// Provider-reported RFC 3339 creation time.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub create_time: String,
}
/// Request a bounded page of stores.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListFileSearchStoresInput {
    /// Zero uses the provider default. Explicit sizes range from one to twenty.
    pub page_size: i64,
    /// Cursor returned by the previous page. Empty starts at the first page.
    pub page_token: String,
}
/// Page of File Search stores in provider order.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct FileSearchStoresPage {
    /// Stores in this page.
    #[serde(deserialize_with = "deserialize_stores")]
    pub file_search_stores: Vec<FileSearchStore>,
    /// Cursor for the following page. Empty ends pagination.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub next_page_token: String,
}
fn deserialize_stores<'de, D: serde::Deserializer<'de>>(
    d: D,
) -> Result<Vec<FileSearchStore>, D::Error> {
    Ok(Option::<Vec<FileSearchStore>>::deserialize(d)?.unwrap_or_default())
}
/// Lookup input identifying a single store.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct GetFileSearchStoreInput {
    /// Provider resource name of the form fileSearchStores/{id}.
    pub name: String,
}

pub(crate) fn valid_name(name: &str) -> bool {
    name.strip_prefix("fileSearchStores/").is_some_and(|id| {
        (1..=40).contains(&id.len())
            && id
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
    })
}
fn valid_token(token: &str) -> bool {
    token.len() <= 4096 && !token.contains(['\r', '\n'])
}
enum StoreError {
    Retry(FailureKind),
    Branch(&'static str, FailureKind),
}
impl StoreError {
    fn attempt<O: Default>(self) -> QueryAttempt<O> {
        let failure = |kind| {
            Failure::new(
                kind,
                "google",
                "fileSearchStores",
                "Gemini store query could not be completed",
            )
        };
        match self {
            Self::Retry(kind) => QueryAttempt::retry(failure(kind), 0.0),
            Self::Branch(branch, kind) => QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind)),
            ),
        }
    }
}

impl Client {
    pub(crate) fn store_request(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
    ) -> Result<ProviderHttpRequest, FailureKind> {
        let credential = self
            .credentials
            .resolve(call)
            .map_err(|_| FailureKind::Authentication)?;
        let key = credential.api_key.reveal();
        if key.is_empty() || !key.bytes().all(|b| (33..=126).contains(&b)) {
            return Err(FailureKind::Authentication);
        }
        Ok(
            ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("X-Goog-Api-Key", key),
        )
    }
    fn read_store_json<T: serde::de::DeserializeOwned>(
        &self,
        call: &Call<'_>,
        path: &str,
        lookup: bool,
    ) -> Result<T, StoreError> {
        let request = self
            .store_request(call, "GET", path)
            .map_err(|kind| StoreError::Branch("defect", kind))?;
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| StoreError::Retry(FailureKind::Transport))?;
        match response.status() {
            200 => {}
            404 if lookup => return Err(StoreError::Branch("notFound", FailureKind::NotFound)),
            408 | 429 | 500.. => return Err(StoreError::Retry(FailureKind::Availability)),
            _ => {
                return Err(StoreError::Branch(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                ));
            }
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    StoreError::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => StoreError::Retry(FailureKind::Transport),
            })?;
        serde_json::from_slice(&body)
            .map_err(|_| StoreError::Branch("invalidResponse", FailureKind::Protocol))
    }
}

/// Query listing the requested page of stores.
pub struct ListFileSearchStoresOperation(pub(crate) Arc<Client>);
impl Query for ListFileSearchStoresOperation {
    type Input = ListFileSearchStoresInput;
    type Output = FileSearchStoresPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListFileSearchStores::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !(0..=20).contains(&input.page_size) || !valid_token(&input.page_token) {
            return StoreError::Branch("defect", FailureKind::Validation).attempt();
        }
        let mut params = BTreeMap::new();
        if input.page_size > 0 {
            params.insert("pageSize".into(), vec![input.page_size.to_string()]);
        }
        if !input.page_token.is_empty() {
            params.insert("pageToken".into(), vec![input.page_token.clone()]);
        }
        let mut path = "/fileSearchStores".to_owned();
        if !params.is_empty() {
            path.push('?');
            path.push_str(&providerhttp::encode_query_values(&params));
        }
        match self
            .0
            .read_store_json::<FileSearchStoresPage>(call, &path, false)
        {
            Ok(page)
                if valid_token(&page.next_page_token)
                    && page.file_search_stores.iter().all(|s| valid_name(&s.name)) =>
            {
                QueryAttempt::branch("listed", page, Receipt::default(), None)
            }
            Ok(_) => StoreError::Branch("invalidResponse", FailureKind::Protocol).attempt(),
            Err(error) => error.attempt(),
        }
    }
}
/// Query returning metadata for the exact requested store.
pub struct GetFileSearchStoreOperation(pub(crate) Arc<Client>);
impl Query for GetFileSearchStoreOperation {
    type Input = GetFileSearchStoreInput;
    type Output = FileSearchStore;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetFileSearchStore::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        if !valid_name(&input.name) {
            return StoreError::Branch("defect", FailureKind::Validation).attempt();
        }
        match self
            .0
            .read_store_json::<FileSearchStore>(call, &format!("/{}", input.name), true)
        {
            Ok(store) if store.name == input.name => {
                QueryAttempt::branch("found", store, Receipt::default(), None)
            }
            Ok(_) => StoreError::Branch("invalidResponse", FailureKind::Protocol).attempt(),
            Err(error) => error.attempt(),
        }
    }
}

/// Bind the list_file_search_stores Query to its typed Step and branch targets.
pub fn new_list_file_search_stores_step<I>(
    config: QueryStepConfig<I, ListFileSearchStoresOperation>,
) -> Result<QueryStep<I, ListFileSearchStoresOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new("Gemini connection provider differs"));
    }
    QueryStep::new(config)
}

/// Bind the get_file_search_store Query to its typed Step and branch targets.
pub fn new_get_file_search_store_step<I>(
    config: QueryStepConfig<I, GetFileSearchStoreOperation>,
) -> Result<QueryStep<I, GetFileSearchStoreOperation>, ValidationError> {
    if config.connection.provider != "google" {
        return Err(ValidationError::new("Gemini connection provider differs"));
    }
    QueryStep::new(config)
}
