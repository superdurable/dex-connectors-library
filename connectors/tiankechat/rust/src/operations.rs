// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, knowledge_page::decode_knowledge_page, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::{
    sync::Arc,
    time::{SystemTime, UNIX_EPOCH},
};

/// Query the provider for the knowledge entry metadata.
pub struct ListKnowledgeEntriesOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
}
impl ListKnowledgeEntriesOperation {
    /// Bind a clock and a fresh 16-byte nonce source for each signed request.
    pub fn with_signing_sources(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
        nonce: impl Fn() -> Option<[u8; 16]> + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
            nonce: Arc::new(nonce),
        }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<Vec<u8>, Box<QueryAttempt<ListKnowledgeEntriesOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        match response.status() {
            200 => {}
            429 => {
                return Err(Box::new(retry(
                    FailureKind::RateLimit,
                    "Provider rate limit",
                    delay,
                )));
            }
            408 | 500.. => {
                return Err(Box::new(retry(
                    FailureKind::Availability,
                    "Provider unavailable",
                    delay,
                )));
            }
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes)
            .map_err(|error| {
            Box::new(match error {
                providerhttp::ProviderHttpError::BodyTooLarge(_) => failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                ),
                _ => retry(FailureKind::Availability, "Response interrupted", 0.0),
            })
        })?;
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "TiankeChat rejected the request",
            )));
        }
        Ok(body)
    }
}
impl Query for ListKnowledgeEntriesOperation {
    type Input = ListKnowledgeEntriesInput;
    type Output = ListKnowledgeEntriesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListKnowledgeEntries::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if (credentials.app_id.starts_with("ap_")
                    || credentials.app_id.starts_with("sb_"))
                    && valid_credential(&credentials.app_id, 128)
                    && credentials.app_secret.reveal().starts_with("tks_")
                    && valid_credential(credentials.app_secret.reveal(), 512) =>
            {
                credentials
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Invalid connection credentials",
                );
            }
        };
        let page = if input.page == 0 { 1 } else { input.page };
        let limit = if input.limit == 0 { 20 } else { input.limit };
        if !(1..=1000000).contains(&page) || !(1..=100).contains(&limit) {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid knowledge page or limit",
            );
        }
        let path = format!("/api/openapi/knowledge?limit={limit}&page={page}");
        let Some(nonce_bytes) = (self.nonce)() else {
            return retry(
                FailureKind::Availability,
                "TiankeChat request nonce unavailable",
                0.0,
            );
        };
        let nonce = hex::encode(nonce_bytes);
        let seconds = match (self.clock)().duration_since(UNIX_EPOCH) {
            Ok(duration) => i128::from(duration.as_secs()),
            Err(error) => {
                -i128::from(error.duration().as_secs())
                    - i128::from(error.duration().subsec_nanos() != 0)
            }
        };
        let canonical = format!("{seconds}\n{nonce}\nGET\n{path}\n");
        let mut signer = Hmac::<Sha256>::new_from_slice(credentials.app_secret.reveal().as_bytes())
            .expect("HMAC accepts any key length");
        signer.update(canonical.as_bytes());
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}{path}", self.client.base_url),
        )
        .header("Accept", "application/json")
        .header("X-App-Id", &credentials.app_id)
        .header("X-Nonce", nonce)
        .header("X-Timestamp", seconds.to_string())
        .header("X-Signature", hex::encode(signer.finalize().into_bytes()));
        match self.fetch(request) {
            Ok(body) => match decode_knowledge_page(&body, limit as usize) {
                Ok(Some(output)) => {
                    QueryAttempt::branch("listed", output, Receipt::default(), None)
                }
                Ok(None) => failed(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                    "TiankeChat rejected the knowledge request",
                ),
                Err(()) => failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid TiankeChat knowledge response",
                ),
            },
            Err(attempt) => *attempt,
        }
    }
}
fn valid_credential(text: &str, limit: usize) -> bool {
    !text.is_empty() && text.len() <= limit && text.bytes().all(|byte| (33..=126).contains(&byte))
}

/// Bind the knowledge entry metadata query to its manifest retry defaults and application branches.
pub fn new_list_knowledge_entries_step<I>(
    config: QueryStepConfig<I, ListKnowledgeEntriesOperation>,
) -> Result<QueryStep<I, ListKnowledgeEntriesOperation>, ValidationError> {
    if config.connection.provider != "tiankechat" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<ListKnowledgeEntriesOutput> {
    QueryAttempt::branch(
        branch,
        ListKnowledgeEntriesOutput::default(),
        Receipt::default(),
        Some(Failure::new(
            kind,
            "tiankechat",
            "listKnowledgeEntries",
            message,
        )),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ListKnowledgeEntriesOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "tiankechat", "listKnowledgeEntries", message),
        delay,
    )
}
