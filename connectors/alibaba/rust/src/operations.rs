// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use sha2::{Digest, Sha256};
use std::{sync::Arc, time::SystemTime};

/// List ECS regions using a signed Alibaba request.
pub struct DescribeRegionsOperation {
    client: Arc<Client>,
    nonce: Arc<dyn Fn() -> Option<[u8; 16]> + Send + Sync>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl DescribeRegionsOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_signing_sources(client, SystemTime::now, || {
            let mut bytes = [0; 16];
            getrandom::fill(&mut bytes).ok()?;
            Some(bytes)
        })
    }
    /// Bind the clock and nonce generator. An unavailable nonce retries before dispatch.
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
}
impl Query for DescribeRegionsOperation {
    type Input = DescribeRegionsInput;
    type Output = DescribeRegionsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::DescribeRegions::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<DescribeRegionsOutput> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if valid_key(c.access_key_id.reveal())
                    && valid_key(c.access_key_secret.reveal()) =>
            {
                c
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Alibaba signing credentials unavailable",
                );
            }
        };
        let timestamp = chrono::DateTime::<chrono::Utc>::from((self.clock)());
        let host = self
            .client
            .endpoint
            .split_once("://")
            .expect("validated endpoint")
            .1
            .split('/')
            .next()
            .expect("endpoint host");
        let empty_hash = hex::encode(Sha256::digest([]));
        let Some(nonce) = (self.nonce)() else {
            return retry(FailureKind::Availability, 0.0);
        };
        let nonce = hex::encode(nonce);
        let date = timestamp.format("%Y-%m-%dT%H:%M:%SZ").to_string();
        let names =
            "host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version";
        let canonical = format!(
            "GET\n/\n\nhost:{host}\nx-acs-action:DescribeRegions\nx-acs-content-sha256:{empty_hash}\nx-acs-date:{date}\nx-acs-signature-nonce:{nonce}\nx-acs-version:2014-05-26\n\n{names}\n{empty_hash}"
        );
        let hash = hex::encode(Sha256::digest(canonical.as_bytes()));
        let signature = hex::encode(hmac(
            credentials.access_key_secret.reveal().as_bytes(),
            &format!("ACS3-HMAC-SHA256\n{hash}"),
        ));
        let authorization = format!(
            "ACS3-HMAC-SHA256 Credential={},SignedHeaders={names},Signature={signature}",
            credentials.access_key_id.reveal()
        );
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}/", self.client.endpoint))
                .header("X-Acs-Action", "DescribeRegions")
                .header("X-Acs-Version", "2014-05-26")
                .header("X-Acs-Date", date)
                .header("X-Acs-Signature-Nonce", nonce)
                .header("X-Acs-Content-Sha256", empty_hash)
                .header("Authorization", authorization)
                .header("Accept", "application/json");
        let Ok(mut response) = self.client.http.send_traced(&request) else {
            return retry(FailureKind::Availability, 0.0);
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
        let bytes =
            match providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes) {
                Ok(bytes) => bytes,
                Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                    return failed(
                        "invalidResponse",
                        FailureKind::ResponseTooLarge,
                        "Alibaba response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, 0.0),
            };
        serde_json::from_str::<Option<ProviderFields>>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(&row.unwrap_or_default(), status, delay))
            .unwrap_or_else(|| {
                failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "ECS returned an invalid regions response",
                )
            })
    }
}
fn valid_key(key: &str) -> bool {
    (1..=512).contains(&key.len()) && key.bytes().all(|c| (0x21..=0x7e).contains(&c))
}
fn hmac(key: &[u8], message: &str) -> [u8; 32] {
    let mut mac = Hmac::<Sha256>::new_from_slice(key).expect("HMAC supports any key length");
    mac.update(message.as_bytes());
    mac.finalize().into_bytes().into()
}
fn field<T: serde::de::DeserializeOwned>(row: &ProviderFields, name: &str) -> Option<Option<T>> {
    row.0
        .get(name)
        .map(|raw| serde_json::from_str(raw.get()).ok())
        .unwrap_or(Some(None))
}
fn decode(
    row: &ProviderFields,
    status: u16,
    delay: f64,
) -> Option<QueryAttempt<DescribeRegionsOutput>> {
    let code = field::<String>(row, "code")?.unwrap_or_default();
    let regions = field::<ProviderFields>(row, "regions")?.unwrap_or_default();
    let entries = field::<Vec<Option<ProviderFields>>>(&regions, "region")?;
    let mut output = Vec::new();
    if let Some(entries) = &entries {
        for entry in entries {
            let empty = ProviderFields::default();
            let item = entry.as_ref().unwrap_or(&empty);
            output.push(ECSRegion {
                region_id: field::<String>(item, "regionid")?.unwrap_or_default(),
                local_name: field::<String>(item, "localname")?.unwrap_or_default(),
                endpoint: field::<String>(item, "regionendpoint")?.unwrap_or_default(),
                status: field::<String>(item, "status")?.unwrap_or_default(),
            });
        }
    }
    if code.starts_with("Throttling") {
        return Some(retry(FailureKind::RateLimit, delay));
    }
    if !code.is_empty() || status != 200 {
        return Some(failed(
            "providerRejected",
            FailureKind::ProviderRejection,
            "ECS rejected the regions request",
        ));
    }
    entries?;
    if output.iter().any(|region| {
        region.region_id.is_empty()
            || region.local_name.is_empty()
            || region.endpoint.is_empty()
            || !matches!(region.status.as_str(), "available" | "soldOut")
    }) {
        return None;
    }
    let output = DescribeRegionsOutput { regions: output };
    Some(QueryAttempt::branch(
        "fetched",
        output,
        Receipt::default(),
        None,
    ))
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<DescribeRegionsOutput> {
    QueryAttempt::branch(
        branch,
        DescribeRegionsOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "alibaba", "describeRegions", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<DescribeRegionsOutput> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "alibaba",
            "describeRegions",
            "Alibaba region query must be retried",
        ),
        delay,
    )
}
/// Bind the fetched branch and optional business outcomes to the Alibaba connection.
pub fn new_describe_regions_step<I>(
    config: QueryStepConfig<I, DescribeRegionsOperation>,
) -> Result<QueryStep<I, DescribeRegionsOperation>, ValidationError> {
    if config.connection.provider != "alibaba" {
        return Err(ValidationError::new("Alibaba provider differs"));
    }
    QueryStep::new(config)
}
