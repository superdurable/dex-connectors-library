// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::de::DeserializeOwned;
use std::{sync::Arc, time::SystemTime};

/// List a page of accessible documents.
pub struct ListDocumentsOperation(pub(crate) Arc<Client>);
impl Query for ListDocumentsOperation {
    type Input = ListDocumentsInput;
    type Output = DocumentsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListDocuments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_documents(
            call,
            "listDocuments",
            "listed",
            search_request(&input.page_token, None),
            page,
        )
    }
}

/// Bind the listDocuments operation to a named Lucid connection and its branch targets.
pub fn new_list_documents_step<I>(
    config: QueryStepConfig<I, ListDocumentsOperation>,
) -> Result<QueryStep<I, ListDocumentsOperation>, ValidationError> {
    if config.connection.provider != "lucid" {
        return Err(ValidationError::new("Lucid provider differs"));
    }
    QueryStep::new(config)
}
/// Read selected metadata for one document.
pub struct GetDocumentOperation(pub(crate) Arc<Client>);
impl Query for GetDocumentOperation {
    type Input = GetDocumentInput;
    type Output = DocumentDetails;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDocument::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let request =
            valid_document_id(&input.id).then(|| (format!("/documents/{}", input.id), None));
        self.0
            .read_documents(call, "getDocument", "found", request, |body, _| {
                details(body, &input.id)
            })
    }
}

/// Bind the getDocument operation to a named Lucid connection and its branch targets.
pub fn new_get_document_step<I>(
    config: QueryStepConfig<I, GetDocumentOperation>,
) -> Result<QueryStep<I, GetDocumentOperation>, ValidationError> {
    if config.connection.provider != "lucid" {
        return Err(ValidationError::new("Lucid provider differs"));
    }
    QueryStep::new(config)
}
/// Search accessible documents by keywords.
pub struct SearchDocumentsOperation(pub(crate) Arc<Client>);
impl Query for SearchDocumentsOperation {
    type Input = SearchDocumentsInput;
    type Output = DocumentsPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchDocuments::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_documents(
            call,
            "searchDocuments",
            "listed",
            search_request(&input.page_token, Some(&input.keywords)),
            page,
        )
    }
}

/// Bind the searchDocuments operation to a named Lucid connection and its branch targets.
pub fn new_search_documents_step<I>(
    config: QueryStepConfig<I, SearchDocumentsOperation>,
) -> Result<QueryStep<I, SearchDocumentsOperation>, ValidationError> {
    if config.connection.provider != "lucid" {
        return Err(ValidationError::new("Lucid provider differs"));
    }
    QueryStep::new(config)
}

impl Client {
    fn read_documents<O: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        success: &str,
        selection: Option<(String, Option<Vec<u8>>)>,
        decode: impl FnOnce(&str, &str) -> Option<O>,
    ) -> QueryAttempt<O> {
        let failure = |kind, message| Failure::new(kind, "lucid", operation, message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                O::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, delay| {
            QueryAttempt::retry(failure(kind, "Lucid request must be retried"), delay)
        };
        let Some((path, body)) = selection else {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid document ID, keywords or page token",
            );
        };
        let key = match self.credentials.resolve(call) {
            Ok(key) if providerhttp::is_header_safe_credential(key.reveal()) => key,
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Lucid credentials unavailable",
                );
            }
        };
        let method = if body.is_some() { "POST" } else { "GET" };
        let mut request =
            providerhttp::ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", key.reveal()))
                .header("Lucid-Api-Version", "1");
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        let mut response = match self.http.send_traced(&request) {
            Ok(response) => response,
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status == 404 && operation == "getDocument" {
            return failed(
                "notFound",
                FailureKind::ProviderRejection,
                "Lucid reported the document missing",
            );
        }
        if status != 200 {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Lucid rejected the request",
            );
        }
        let link = response.headers().get("Link").unwrap_or("").to_owned();
        let bytes = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(bytes) => bytes,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Lucid response exceeds the byte limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, 0.0),
        };
        match decode(&String::from_utf8_lossy(&bytes), &link) {
            Some(value) => QueryAttempt::branch(success, value, Receipt::default(), None),
            None => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Lucid document metadata or pagination",
            ),
        }
    }
}

fn valid_document_id(id: &str) -> bool {
    id.len() == 36
        && id.bytes().enumerate().all(|(i, b)| {
            if matches!(i, 8 | 13 | 18 | 23) {
                b == b'-'
            } else {
                b.is_ascii_hexdigit()
            }
        })
}

fn search_request(token: &str, keywords: Option<&str>) -> Option<(String, Option<Vec<u8>>)> {
    if !valid_token(token) {
        return None;
    }
    let mut body = serde_json::json!({"excludeTrashed":true});
    if let Some(keywords) = keywords {
        let keywords = keywords.trim();
        if keywords.is_empty() || keywords.chars().count() > 400 {
            return None;
        }
        body["keywords"] = keywords.into();
    }
    let mut params =
        std::collections::BTreeMap::from([("pageSize".to_owned(), vec!["200".to_owned()])]);
    if !token.is_empty() {
        params.insert("pageToken".to_owned(), vec![token.to_owned()]);
    }
    Some((
        format!(
            "/documents/search?{}",
            providerhttp::encode_query_values(&params)
        ),
        Some(body.to_string().into_bytes()),
    ))
}

fn valid_token(token: &str) -> bool {
    token.len() <= 2048 && !token.chars().any(char::is_control)
}

fn page(body: &str, link: &str) -> Option<DocumentsPage> {
    let rows: Vec<ProviderFields> = serde_json::from_str(body).ok()?;
    let mut documents = Vec::with_capacity(rows.len());
    for row in rows {
        let id: String = field(&row, "documentid")?;
        let title: String = field(&row, "title")?;
        if id.is_empty() || title.trim().is_empty() {
            return None;
        }
        documents.push(DocumentMetadata { id, title });
    }
    Some(DocumentsPage {
        documents,
        next_page_token: next_token(link)?,
    })
}
fn details(body: &str, requested: &str) -> Option<DocumentDetails> {
    let row: ProviderFields = serde_json::from_str(body).ok()?;
    let id: String = field(&row, "documentid")?;
    let title: String = field(&row, "title")?;
    let product: String = field(&row, "product")?;
    let version: i64 = optional_field(&row, "version")?;
    let page_count: i64 = optional_field(&row, "pagecount")?;
    if !id.eq_ignore_ascii_case(requested)
        || title.trim().is_empty()
        || !matches!(product.as_str(), "lucidchart" | "lucidscale" | "lucidspark")
        || version < 0
        || page_count < 0
    {
        return None;
    }
    Some(DocumentDetails {
        id,
        title,
        product,
        version,
        page_count,
        can_edit: optional_field(&row, "canedit")?,
    })
}
fn field<T: DeserializeOwned>(row: &ProviderFields, key: &str) -> Option<T> {
    serde_json::from_str(row.0.get(key)?.get()).ok()
}
fn optional_field<T: DeserializeOwned + Default>(row: &ProviderFields, key: &str) -> Option<T> {
    match row.0.get(key) {
        None => Some(T::default()),
        Some(raw) => Some(
            serde_json::from_str::<Option<T>>(raw.get())
                .ok()?
                .unwrap_or_default(),
        ),
    }
}
fn next_token(link: &str) -> Option<String> {
    if link.is_empty() {
        return Some(String::new());
    }
    for segment in link.split(',') {
        let (target, attrs) = segment.trim().split_once(';')?;
        if !attrs
            .split(';')
            .any(|attribute| matches!(attribute.trim(), "rel=next" | "rel=\"next\""))
        {
            continue;
        }
        let raw = target.trim().strip_prefix('<')?.strip_suffix('>')?;
        if raw.bytes().any(|b| b < 32 || b == 127) {
            return None;
        }
        let (scheme, authority_path) = raw.split_once("://")?;
        let (authority, tail) = authority_path.split_once('/')?;
        if !scheme.eq_ignore_ascii_case("https") || authority.rsplit('@').next()? != "api.lucid.co"
        {
            return None;
        }
        let (path, query) = tail.split('#').next()?.split_once('?')?;
        if !matches!(
            percent_encoding::percent_decode_str(path)
                .decode_utf8()
                .ok()?
                .as_ref(),
            "v1/documents/search" | "documents/search"
        ) {
            return None;
        }
        let mut tokens = query.split('&').filter_map(|pair| {
            if pair.contains(';') || !valid_escapes(pair) {
                return None;
            }
            let (key, value) = pair.split_once('=').unwrap_or((pair, ""));
            let key = decode_component(key)?;
            (key == "pageToken").then(|| decode_component(value))
        });
        let token = tokens.next()??;
        if tokens.next().is_some() || token.is_empty() || !valid_token(&token) {
            return None;
        }
        return Some(token);
    }
    Some(String::new())
}
fn valid_escapes(value: &str) -> bool {
    let bytes = value.as_bytes();
    bytes.iter().enumerate().all(|(i, &b)| {
        b != b'%'
            || bytes
                .get(i + 1..i + 3)
                .is_some_and(|pair| pair.iter().all(u8::is_ascii_hexdigit))
    })
}
fn decode_component(value: &str) -> Option<String> {
    percent_encoding::percent_decode_str(&value.replace('+', " "))
        .decode_utf8()
        .ok()
        .map(|s| s.into_owned())
}
