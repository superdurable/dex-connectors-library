// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    AgentSummary, Client, ListAgentsInput, ListAgentsOutput, generated_definitions,
    provider_fields::ProviderFields,
};
use base64::Engine;
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::{sync::Arc, time::SystemTime};

/// Reads one bounded Useasy directory page with fresh signing credentials.
pub struct ListAgentsOperation(pub(crate) Arc<Client>);
impl Query for ListAgentsOperation {
    type Input = ListAgentsInput;
    type Output = ListAgentsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAgents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.list_page(call, input) {
            Ok(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            Err(UseasyFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "useasy",
                    "listAgents",
                    "Useasy agent listing requires another attempt",
                ),
                delay,
            ),
            Err(UseasyFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                ListAgentsOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "useasy",
                    "listAgents",
                    "Useasy agent listing could not be completed",
                )),
            ),
        }
    }
}
/// Bind listAgents to its typed Step input and branches.
pub fn new_list_agents_step<I>(
    config: QueryStepConfig<I, ListAgentsOperation>,
) -> Result<QueryStep<I, ListAgentsOperation>, ValidationError> {
    if config.connection.provider != "useasy" {
        return Err(ValidationError::new("Useasy connection provider differs"));
    }
    QueryStep::new(config)
}
enum UseasyFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl UseasyFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn unavailable() -> Self {
        Self::Retry(FailureKind::Availability, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
impl Client {
    fn list_page(
        &self,
        call: &Call<'_>,
        input: &ListAgentsInput,
    ) -> Result<ListAgentsOutput, UseasyFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| UseasyFailure::invalid_credentials())?;
        let id = keys.app_id.reveal();
        let secret = keys.secret_key.reveal();
        if id.is_empty()
            || id.len() > 32
            || !id.bytes().all(|b| b.is_ascii_digit())
            || secret.is_empty()
            || secret.len() > 512
            || !secret.bytes().all(|b| (33..=126).contains(&b))
        {
            return Err(UseasyFailure::invalid_credentials());
        }
        let page = if input.page == 0 { 1 } else { input.page };
        let size = if input.page_size == 0 {
            20
        } else {
            input.page_size
        };
        if !(1..=50000).contains(&page) || !(1..=100).contains(&size) {
            return Err(UseasyFailure::Branch("defect", FailureKind::Validation));
        }
        let (seconds, nonce) = (self.signing_values)().ok_or_else(UseasyFailure::unavailable)?;
        let mut mac =
            Hmac::<Sha256>::new_from_slice(secret.as_bytes()).expect("HMAC accepts any key length");
        mac.update(format!("{id}{seconds}{nonce}").as_bytes());
        let signature =
            base64::engine::general_purpose::STANDARD.encode(mac.finalize().into_bytes());
        let request = ProviderHttpRequest::new(
            "POST",
            format!("{}/openapi/platform/v1/agent/list", self.base_url),
        )
        .header("Accept", "application/json")
        .header("Content-Type", "application/json;charset=utf-8")
        .header("Appid", id)
        .header("Nonce", nonce.to_string())
        .header("Timestamp", seconds.to_string())
        .header("Signature", signature)
        .body(
            serde_json::json!({"page":page,"pageSize":size})
                .to_string()
                .into_bytes(),
        );
        let wire = self.fetch(&request)?;
        decode_page(&wire, page, size)
    }
    fn fetch(&self, request: &ProviderHttpRequest) -> Result<ProviderFields, UseasyFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| UseasyFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => return Err(UseasyFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(UseasyFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    UseasyFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => UseasyFailure::unavailable(),
            })?;
        match response.status() {
            200 => {}
            status => {
                return Err(UseasyFailure::Branch(
                    "providerRejected",
                    match status {
                        401 => FailureKind::Authentication,
                        403 => FailureKind::Authorization,
                        _ => FailureKind::ProviderRejection,
                    },
                ));
            }
        }
        let wire = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| UseasyFailure::protocol())?;
        Ok(wire)
    }
}
fn decode_page(
    wire: &ProviderFields,
    page: i64,
    size: i64,
) -> Result<ListAgentsOutput, UseasyFailure> {
    let code: String = default_field(wire, "code")?;
    let success: bool = default_field(wire, "success")?;
    if code.is_empty() {
        return Err(UseasyFailure::protocol());
    }
    if !success || code != "200" {
        return Err(UseasyFailure::Branch(
            "providerRejected",
            FailureKind::ProviderRejection,
        ));
    }
    let data: ProviderFields = wire.value("data").ok_or_else(UseasyFailure::protocol)?;
    let pagination: ProviderFields = data.value("page").ok_or_else(UseasyFailure::protocol)?;
    let rows: Vec<ProviderFields> = data.value("list").ok_or_else(UseasyFailure::protocol)?;
    let total: i64 = default_field(&pagination, "total")?;
    let total_pages: i64 = default_field(&pagination, "totalpage")?;
    if total < 0
        || total_pages < 0
        || default_field::<i64>(&pagination, "pagenumber")? != page
        || default_field::<i64>(&pagination, "pagesize")? <= 0
        || rows.len() > size as usize
    {
        return Err(UseasyFailure::protocol());
    }
    let mut agents = Vec::with_capacity(rows.len());
    for row in rows {
        let id: String = default_field(&row, "_id")?;
        let number: String = default_field(&row, "agentnumber")?;
        let status: i64 = row.value("status").ok_or_else(UseasyFailure::protocol)?;
        if id.is_empty()
            || id.len() > 128
            || number.is_empty()
            || number.len() > 128
            || !(0..=1).contains(&status)
        {
            return Err(UseasyFailure::protocol());
        }
        agents.push(AgentSummary {
            id,
            number,
            enabled: status == 1,
        });
    }
    Ok(ListAgentsOutput {
        agents,
        page,
        total,
        total_pages,
    })
}
fn default_field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    key: &str,
) -> Result<T, UseasyFailure> {
    wire.optional(key)
        .map(Option::unwrap_or_default)
        .ok_or_else(UseasyFailure::protocol)
}
