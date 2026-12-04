// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use hmac::{Hmac, Mac};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, sync::Arc, time::SystemTime};

/// List ECS regions using a signed Volcengine request.
pub struct DescribeRegionsOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}

impl DescribeRegionsOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_clock(client, SystemTime::now)
    }
    /// Bind the clock used to timestamp the signed request.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
}
impl Query for DescribeRegionsOperation {
    type Input = DescribeRegionsInput;
    type Output = DescribeRegionsOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::DescribeRegions::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<DescribeRegionsOutput> {
        if !(0..=20).contains(&input.max_results)
            || input.next_token.len() > 2048
            || input.next_token.trim() != input.next_token
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid ECS page size or token",
            );
        }
        let credentials = match self.client.credentials.resolve(call) {
            Ok(c)
                if valid_key(c.access_key_id.reveal())
                    && valid_key(c.secret_access_key.reveal()) =>
            {
                c
            }
            _ => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Volcengine signing credentials unavailable",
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
        let date = timestamp.format("%Y%m%dT%H%M%SZ").to_string();
        let max_results = if input.max_results == 0 {
            10
        } else {
            input.max_results
        };
        let mut params = BTreeMap::from([
            ("Action".to_owned(), vec!["DescribeRegions".into()]),
            ("Version".into(), vec!["2020-04-01".into()]),
            ("MaxResults".into(), vec![max_results.to_string()]),
        ]);
        if !input.next_token.is_empty() {
            params.insert("NextToken".to_owned(), vec![input.next_token.clone()]);
        }
        let query = providerhttp::encode_query_values(&params).replace('+', "%20");
        let canonical =
            format!("GET\n/\n{query}\nhost:{host}\nx-date:{date}\n\nhost;x-date\n{empty_hash}");
        let hash = hex::encode(Sha256::digest(canonical.as_bytes()));
        let day = &date[..8];
        let scope = format!(
            "{day}/{}/{}/request",
            self.client.region, self.client.service
        );
        let mut signing_key = hmac(credentials.secret_access_key.reveal().as_bytes(), day);
        for part in [
            self.client.region.as_str(),
            self.client.service.as_str(),
            "request",
        ] {
            signing_key = hmac(&signing_key, part);
        }
        let signature = hex::encode(hmac(
            &signing_key,
            &format!("HMAC-SHA256\n{date}\n{scope}\n{hash}"),
        ));
        let authorization = format!(
            "HMAC-SHA256 Credential={}/{scope}, SignedHeaders=host;x-date, Signature={signature}",
            credentials.access_key_id.reveal()
        );
        let request = providerhttp::ProviderHttpRequest::new(
            "GET",
            format!("{}/?{query}", self.client.endpoint),
        )
        .header("X-Date", date)
        .header("Region", &self.client.region)
        .header("Service", &self.client.service)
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
                        "Volcengine response exceeded the configured limit",
                    );
                }
                Err(_) => return retry(FailureKind::Availability, 0.0),
            };
        serde_json::from_str::<Option<ProviderFields>>(&String::from_utf8_lossy(&bytes))
            .ok()
            .and_then(|row| decode(&row.unwrap_or_default(), status, delay))
            .unwrap_or_else(|| {
                if status != 200 {
                    return failed(
                        "providerRejected",
                        FailureKind::ProviderRejection,
                        "ECS rejected the request",
                    );
                }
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
    let metadata = field::<ProviderFields>(row, "responsemetadata")??;
    let error = field::<ProviderFields>(&metadata, "error")?;
    let result = field::<ProviderFields>(row, "result")?.unwrap_or_default();
    let next_token = field::<String>(&result, "nexttoken")?.unwrap_or_default();
    let entries = field::<Vec<Option<ProviderFields>>>(&result, "regions")?;
    let mut region_ids = Vec::new();
    if let Some(entries) = &entries {
        for entry in entries {
            let empty = ProviderFields::default();
            region_ids.push(
                field::<String>(entry.as_ref().unwrap_or(&empty), "regionid")?.unwrap_or_default(),
            );
        }
    }
    let code = if let Some(error) = error {
        field::<String>(&error, "code")?.filter(|s| !s.is_empty())?
    } else {
        entries?;
        if region_ids.len() > 20 || region_ids.iter().any(String::is_empty) {
            return None;
        }
        String::new()
    };
    if code == "FlowLimitExceeded" {
        return Some(retry(FailureKind::RateLimit, delay));
    }
    if code == "InternalError" {
        return Some(retry(FailureKind::Availability, delay));
    }
    if !code.is_empty() || status != 200 {
        let kind = if status == 401 || code.contains("Auth") || code.contains("Signature") {
            FailureKind::Authentication
        } else if status == 403 || code.contains("Permission") {
            FailureKind::Authorization
        } else if status == 400 {
            FailureKind::Validation
        } else {
            FailureKind::ProviderRejection
        };
        return Some(failed(
            "providerRejected",
            kind,
            "ECS rejected DescribeRegions",
        ));
    }
    let output = DescribeRegionsOutput {
        region_ids,
        next_token,
    };
    Some(QueryAttempt::branch(
        "listed",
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
        Some(Failure::new(kind, "volcengine", "describeRegions", message)),
    )
}
fn retry(kind: FailureKind, delay: f64) -> QueryAttempt<DescribeRegionsOutput> {
    QueryAttempt::retry(
        Failure::new(
            kind,
            "volcengine",
            "describeRegions",
            "Volcengine region query must be retried",
        ),
        delay,
    )
}
/// Bind the listed branch and optional business outcomes to the Volcengine connection.
pub fn new_describe_regions_step<I>(
    config: QueryStepConfig<I, DescribeRegionsOperation>,
) -> Result<QueryStep<I, DescribeRegionsOperation>, ValidationError> {
    if config.connection.provider != "volcengine" {
        return Err(ValidationError::new("Volcengine provider differs"));
    }
    QueryStep::new(config)
}
