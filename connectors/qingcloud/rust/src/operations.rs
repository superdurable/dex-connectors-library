// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, zone_response::*};
use base64::{Engine, engine::general_purpose::STANDARD};
use chrono::{DateTime, SecondsFormat, Utc};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use percent_encoding::{AsciiSet, NON_ALPHANUMERIC, utf8_percent_encode};
use ring::hmac;
use std::{sync::Arc, time::SystemTime};
/// Query the zones visible to the connected account.
pub struct DescribeZonesOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl DescribeZonesOperation {
    pub(crate) fn new(client: Arc<Client>) -> Self {
        Self::with_clock(client, SystemTime::now)
    }
    /// Bind a signing clock used for request timestamps and HTTP-date retry delays.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
    fn fetch(
        &self,
        request: providerhttp::ProviderHttpRequest,
    ) -> Result<(Vec<u8>, f64), Box<QueryAttempt<ZonesPage>>> {
        let mut response = self.client.http.send_traced(&request).map_err(|_| {
            Box::new(retry(
                FailureKind::Transport,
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
                _ => retry(FailureKind::Transport, "Response interrupted", 0.0),
            })
        })?;
        if response.status() != 200 {
            return Err(Box::new(failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "QingCloud rejected the query",
            )));
        }
        Ok((body, delay))
    }
}
impl Query for DescribeZonesOperation {
    type Input = DescribeZonesInput;
    type Output = ZonesPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::DescribeZones::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        let credentials = match self.client.credentials.resolve(call) {
            Ok(credentials)
                if valid_key_id(&credentials.access_key_id)
                    && !credentials.secret_access_key.reveal().is_empty() =>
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
        let timestamp =
            DateTime::<Utc>::from((self.clock)()).to_rfc3339_opts(SecondsFormat::Secs, true);
        let prefix = format!(
            "access_key_id={}&action=DescribeZones&limit=100",
            escape(&credentials.access_key_id)
        );
        let suffix = format!(
            "&signature_method=HmacSHA256&signature_version=1&time_stamp={}&version=1",
            escape(&timestamp)
        );
        let key = hmac::Key::new(
            hmac::HMAC_SHA256,
            credentials.secret_access_key.reveal().as_bytes(),
        );
        let signature = STANDARD
            .encode(hmac::sign(&key, format!("GET\n/iaas/\n{prefix}{suffix}").as_bytes()).as_ref());
        let url = format!(
            "{}/iaas/?{prefix}&signature={}{suffix}",
            self.client.origin,
            escape(&signature)
        );
        let request =
            providerhttp::ProviderHttpRequest::new("GET", url).header("Accept", "application/json");
        match self.fetch(request) {
            Ok((body, delay)) => zone_response(&body, delay).unwrap_or_else(|| {
                failed(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid DescribeZones response",
                )
            }),
            Err(outcome) => *outcome,
        }
    }
}
fn valid_key_id(value: &str) -> bool {
    !value.is_empty() && value.len() <= 128 && value.bytes().all(|b| (33..127).contains(&b))
}
fn escape(value: &str) -> String {
    const RESERVED: &AsciiSet = &NON_ALPHANUMERIC
        .remove(b'-')
        .remove(b'.')
        .remove(b'_')
        .remove(b'~');
    utf8_percent_encode(value, RESERVED).to_string()
}
fn zone_response(body: &[u8], delay: f64) -> Option<QueryAttempt<ZonesPage>> {
    let reply: ZoneEnvelope = decode(body)?;
    match reply.code? {
        0 => {}
        5000 | 5100 | 5200 | 5300 => {
            return Some(retry(
                FailureKind::Availability,
                "QingCloud temporarily unavailable",
                delay,
            ));
        }
        _ => {
            return Some(failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "QingCloud rejected DescribeZones",
            ));
        }
    }
    let total_count = reply.total_count?;
    if reply.action != "DescribeZonesResponse"
        || reply.zones.len() > 100
        || total_count < (reply.zones.len() as i64)
    {
        return None;
    }
    let mut zones = Vec::with_capacity(reply.zones.len());
    for row in reply.zones {
        if row.zone_id.is_empty() || !matches!(row.status.as_str(), "active" | "faulty" | "defunct")
        {
            return None;
        }
        zones.push(Zone {
            zone_id: row.zone_id,
            status: row.status,
        });
    }
    Some(QueryAttempt::branch(
        "listed",
        ZonesPage { zones, total_count },
        Receipt::default(),
        None,
    ))
}
/// Bind the zone list query to its manifest retry defaults and application branches.
pub fn new_describe_zones_step<I>(
    config: QueryStepConfig<I, DescribeZonesOperation>,
) -> Result<QueryStep<I, DescribeZonesOperation>, ValidationError> {
    if config.connection.provider != "qingcloud" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<ZonesPage> {
    QueryAttempt::branch(
        branch,
        ZonesPage::default(),
        Receipt::default(),
        Some(Failure::new(kind, "qingcloud", "describeZones", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<ZonesPage> {
    QueryAttempt::retry(
        Failure::new(kind, "qingcloud", "describeZones", message),
        delay,
    )
}
