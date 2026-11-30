// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, region_response::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use ring::digest;
use std::{sync::Arc, time::SystemTime};
/// Query the regions and zones visible to the connected account.
pub struct GetRegionOperation {
    client: Arc<Client>,
}
impl GetRegionOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self { client }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<(Vec<u8>, f64), Box<QueryAttempt<GetRegionOutput>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Availability,
                "Provider request failed",
                0.0,
            ))
        })?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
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
        if response.status() != 200 {
            let kind = match response.status() {
                401 => FailureKind::Authentication,
                403 => FailureKind::Authorization,
                _ => FailureKind::ProviderRejection,
            };
            return Err(Box::new(failed(
                "providerRejected",
                kind,
                "UCloud rejected the request",
            )));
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
        Ok((body, delay))
    }
}
impl Query for GetRegionOperation {
    type Input = GetRegionInput;
    type Output = GetRegionOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRegion::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_credential(credentials.public_key.reveal())
                    && valid_credential(credentials.private_key.reveal()) =>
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
        let public_key = credentials.public_key.reveal();
        let mut signature = digest::Context::new(&digest::SHA1_FOR_LEGACY_USE_ONLY);
        for field in [
            "ActionGetRegionPublicKey",
            public_key,
            credentials.private_key.reveal(),
        ] {
            signature.update(field.as_bytes());
        }
        let request=providerhttp::ProviderHttpRequest::new("POST",&self.client.origin)
            .header("Accept","application/json").header("Content-Type","application/json")
            .body(serde_json::json!({"Action":"GetRegion","PublicKey":public_key,"Signature":hex(signature.finish().as_ref())}).to_string().into_bytes());
        match self.fetch(request) {
            Ok((body, delay)) => region_response(&body, delay).unwrap_or_else(|| {
                failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid GetRegion response",
                )
            }),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_credential(text: &str) -> bool {
    !text.is_empty() && text.len() <= 512 && text.bytes().all(|b| (33..127).contains(&b))
}
fn hex(bytes: &[u8]) -> String {
    use std::fmt::Write;
    let mut output = String::with_capacity(bytes.len() * 2);
    for byte in bytes {
        write!(output, "{byte:02x}").expect("String formatting cannot fail");
    }
    output
}
fn region_response(body: &[u8], delay: f64) -> Option<QueryAttempt<GetRegionOutput>> {
    let reply: RegionEnvelope = decode(body)?;
    if reply.action != "GetRegionResponse" {
        return None;
    }
    let kind = match reply.code? {
        0 => {
            let mut regions = Vec::with_capacity(reply.regions.len());
            for row in reply.regions {
                if row.region_name.is_empty() || row.region.is_empty() || row.zone.is_empty() {
                    return None;
                }
                regions.push(RegionInfo {
                    region_id: row.region_id?,
                    region_name: row.region_name,
                    is_default: row.is_default?,
                    bit_maps: row.bit_maps?,
                    region: row.region,
                    zone: row.zone,
                });
            }
            return Some(QueryAttempt::branch(
                "found",
                GetRegionOutput { regions },
                Receipt::default(),
                None,
            ));
        }
        110 | 130 | 150 => {
            return Some(retry(
                FailureKind::Availability,
                "UCloud temporarily unavailable",
                delay,
            ));
        }
        153 => return Some(retry(FailureKind::RateLimit, "UCloud rate limit", delay)),
        170 | 171 | 172 | 174 => FailureKind::Authentication,
        293 | 294 | 295 | 299 => FailureKind::Authorization,
        _ => FailureKind::ProviderRejection,
    };
    Some(failed(
        "providerRejected",
        kind,
        "UCloud rejected GetRegion",
    ))
}
/// Bind the region list query to its manifest retry defaults and application branches.
pub fn new_get_region_step<I>(
    config: QueryStepConfig<I, GetRegionOperation>,
) -> Result<QueryStep<I, GetRegionOperation>, ValidationError> {
    if config.connection.provider != "ucloud" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<GetRegionOutput> {
    QueryAttempt::branch(
        branch,
        GetRegionOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "ucloud", "getRegion", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetRegionOutput> {
    QueryAttempt::retry(Failure::new(kind, "ucloud", "getRegion", message), delay)
}
