// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, QueryRoutesInput, RouteQueryResult, generated_definitions,
    provider_fields::ProviderFields,
};

use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use std::collections::BTreeMap;

use std::{sync::Arc, time::SystemTime};

/// Reads the standard route history for an application-owned waybill.
pub struct QueryRoutesOperation(pub(crate) Arc<Client>);
impl Query for QueryRoutesOperation {
    type Input = QueryRoutesInput;
    type Output = RouteQueryResult;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryRoutes::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.read_routes(call, input) {
            Ok(detail) => QueryAttempt::branch("found", detail, Receipt::default(), None),
            Err(SfExpressFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "sfexpress",
                    "queryRoutes",
                    "SfExpress standard route query requires another attempt",
                ),
                delay,
            ),
            Err(SfExpressFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                RouteQueryResult::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "sfexpress",
                    "queryRoutes",
                    "SfExpress standard route query could not be completed",
                )),
            ),
        }
    }
}
/// Bind queryRoutes to its typed Step input and branches.
pub fn new_query_routes_step<I>(
    config: QueryStepConfig<I, QueryRoutesOperation>,
) -> Result<QueryStep<I, QueryRoutesOperation>, ValidationError> {
    if config.connection.provider != "sfexpress" {
        return Err(ValidationError::new(
            "SfExpress connection provider differs",
        ));
    }
    QueryStep::new(config)
}
enum SfExpressFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl SfExpressFailure {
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
    fn read_routes(
        &self,
        call: &Call<'_>,
        input: &QueryRoutesInput,
    ) -> Result<RouteQueryResult, SfExpressFailure> {
        let waybill = &input.waybill_number;
        if !(8..=30).contains(&waybill.len())
            || !waybill
                .bytes()
                .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
        {
            return Err(SfExpressFailure::Branch("defect", FailureKind::Validation));
        }
        let credentials = self
            .credentials
            .resolve(call)
            .map_err(|_| SfExpressFailure::invalid_credentials())?;
        let partner = credentials.partner_id;
        let key = credentials.checkword.reveal();
        if !(1..=64).contains(&partner.len())
            || !partner.bytes().all(|b| b.is_ascii_graphic())
            || !(1..=2048).contains(&key.len())
            || key.trim() != key
        {
            return Err(SfExpressFailure::invalid_credentials());
        }
        let timestamp = match (self.clock)().duration_since(SystemTime::UNIX_EPOCH) {
            Ok(t) => i128::from(t.as_secs()),
            Err(e) => {
                -(i128::from(e.duration().as_secs()) + i128::from(e.duration().subsec_nanos() != 0))
            }
        }
        .to_string();
        let message = format!(
            r#"{{"language":"0","trackingType":"1","trackingNumber":["{waybill}"],"methodType":"1"}}"#
        );
        let mut id = (self.nonce)().ok_or_else(SfExpressFailure::unavailable)?;
        id[6] = (id[6] & 15) | 0x40;
        id[8] = (id[8] & 63) | 0x80;
        let raw = format!("{:032x}", u128::from_be_bytes(id));
        let request_id = format!(
            "{}-{}-{}-{}-{}",
            &raw[..8],
            &raw[8..12],
            &raw[12..16],
            &raw[16..20],
            &raw[20..]
        );
        let escaped = providerhttp::encode_query_values(&BTreeMap::from([(
            "v".into(),
            vec![format!("{message}{timestamp}{key}")],
        )]));
        let digest = STANDARD.encode(md5::compute(&escaped.as_bytes()[2..]).0);
        let form = BTreeMap::from([
            ("msgData".into(), vec![message]),
            ("msgDigest".into(), vec![digest]),
            ("partnerID".into(), vec![partner]),
            ("requestID".into(), vec![request_id]),
            ("serviceCode".into(), vec!["EXP_RECE_SEARCH_ROUTES".into()]),
            ("timestamp".into(), vec![timestamp]),
        ]);
        let request = ProviderHttpRequest::new("POST", format!("{}/std/service", self.base_url))
            .header(
                "Content-Type",
                "application/x-www-form-urlencoded; charset=UTF-8",
            )
            .header("Accept", "application/json")
            .body(providerhttp::encode_query_values(&form));
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| SfExpressFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            429 => return Err(SfExpressFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(SfExpressFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|e| match e {
                ProviderHttpError::BodyTooLarge(_) => {
                    SfExpressFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => SfExpressFailure::unavailable(),
            })?;
        if status != 200 {
            return Err(SfExpressFailure::Branch(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 | 412 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
            ));
        }
        decode(&body, waybill, delay)
    }
}
fn decode(body: &[u8], waybill: &str, delay: f64) -> Result<RouteQueryResult, SfExpressFailure> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body))
        .map_err(|_| SfExpressFailure::protocol())?;
    let code = text(&wire, "apiresultcode")?;
    if code.is_empty() {
        return Err(SfExpressFailure::protocol());
    }
    if code != "A1000" {
        return Err(rejected(&code, delay));
    }
    let business: ProviderFields = serde_json::from_str(&text(&wire, "apiresultdata")?)
        .map_err(|_| SfExpressFailure::protocol())?;
    let success = read::<bool>(&business, "success")?.ok_or_else(SfExpressFailure::protocol)?;
    let error = text(&business, "errorcode")?;
    let data = read::<ProviderFields>(&business, "msgdata")?.unwrap_or_default();
    let mut entries = read::<Vec<ProviderFields>>(&data, "routeresps")?.unwrap_or_default();
    if !success {
        return Err(rejected(&error, delay));
    }
    if entries.len() != 1 {
        return Err(SfExpressFailure::protocol());
    }
    let entry = entries.pop().expect("one route response");
    let waybill_number = text(&entry, "mailno")?;
    let events =
        read::<Vec<ProviderFields>>(&entry, "routes")?.ok_or_else(SfExpressFailure::protocol)?;
    if waybill_number != waybill || events.len() > 100 {
        return Err(SfExpressFailure::protocol());
    }
    let mut routes = Vec::with_capacity(events.len());
    for event in events {
        let occurred_at = text(&event, "accepttime")?;
        let opcode = text(&event, "opcode")?;
        if occurred_at.is_empty() || opcode.is_empty() || text(&event, "remark")?.is_empty() {
            return Err(SfExpressFailure::protocol());
        }
        routes.push(crate::RouteEvent {
            occurred_at,
            opcode,
        });
    }
    Ok(RouteQueryResult {
        waybill_number,
        routes,
    })
}
fn rejected(code: &str, delay: f64) -> SfExpressFailure {
    match code {
        "A1005" | "A1009" | "A1099" => SfExpressFailure::Retry(FailureKind::Availability, delay),
        _ => SfExpressFailure::Branch("providerRejected", FailureKind::ProviderRejection),
    }
}
fn read<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    key: &str,
) -> Result<Option<T>, SfExpressFailure> {
    fields.optional(key).ok_or_else(SfExpressFailure::protocol)
}
fn text(fields: &ProviderFields, key: &str) -> Result<String, SfExpressFailure> {
    Ok(read(fields, key)?.unwrap_or_default())
}
