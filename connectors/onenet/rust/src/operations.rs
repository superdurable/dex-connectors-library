// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DeviceDetail, QueryDeviceDetailInput, generated_definitions,
    provider_fields::ProviderFields,
};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::collections::BTreeMap;

use std::{sync::Arc, time::SystemTime};

/// Reads device metadata with a freshly signed product-scoped request.
pub struct QueryDeviceDetailOperation(pub(crate) Arc<Client>);
impl Query for QueryDeviceDetailOperation {
    type Input = QueryDeviceDetailInput;
    type Output = DeviceDetail;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryDeviceDetail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.read_device(call, input) {
            Ok(detail) => QueryAttempt::branch("found", detail, Receipt::default(), None),
            Err(OneNetFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "onenet",
                    "queryDeviceDetail",
                    "OneNet device detail query requires another attempt",
                ),
                delay,
            ),
            Err(OneNetFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                DeviceDetail::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "onenet",
                    "queryDeviceDetail",
                    "OneNet device detail query could not be completed",
                )),
            ),
        }
    }
}
/// Bind queryDeviceDetail to its typed Step input and branches.
pub fn new_query_device_detail_step<I>(
    config: QueryStepConfig<I, QueryDeviceDetailOperation>,
) -> Result<QueryStep<I, QueryDeviceDetailOperation>, ValidationError> {
    if config.connection.provider != "onenet" {
        return Err(ValidationError::new("OneNet connection provider differs"));
    }
    QueryStep::new(config)
}
enum OneNetFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl OneNetFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn unavailable() -> Self {
        Self::Retry(FailureKind::Transport, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}

impl Client {
    fn read_device(
        &self,
        call: &Call<'_>,
        input: &QueryDeviceDetailInput,
    ) -> Result<DeviceDetail, OneNetFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| OneNetFailure::invalid_credentials())?;
        if !(1..=32).contains(&keys.user_id.len())
            || !keys.user_id.bytes().all(|c| c.is_ascii_digit())
            || !(1..=128).contains(&keys.product_id.len())
            || !keys
                .product_id
                .bytes()
                .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_'))
            || !(1..=256).contains(&input.device_name.len())
            || input.device_name.trim() != input.device_name
            || input.device_name.chars().any(char::is_control)
        {
            return Err(OneNetFailure::invalid_credentials());
        }
        let key = STANDARD
            .decode(keys.access_key.reveal().replace(['\r', '\n'], ""))
            .map_err(|_| OneNetFailure::invalid_credentials())?;
        if key.is_empty() {
            return Err(OneNetFailure::invalid_credentials());
        }
        let authorization = authorization(&keys.user_id, &key, (self.clock)());
        let query = BTreeMap::from([
            ("device_name".into(), vec![input.device_name.clone()]),
            ("product_id".into(), vec![keys.product_id]),
        ]);
        let request = ProviderHttpRequest::new(
            "GET",
            format!(
                "{}/device/detail?{}",
                self.base_url,
                providerhttp::encode_query_values(&query)
            ),
        )
        .header("Accept", "application/json")
        .header("Authorization", &authorization);
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| OneNetFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            429 => return Err(OneNetFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(OneNetFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    OneNetFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => OneNetFailure::unavailable(),
            })?;
        if status != 200 {
            return Err(OneNetFailure::Branch(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        decode_detail(&bytes, keys.access_key.reveal(), &authorization)
    }
}
fn authorization(user: &str, key: &[u8], now: SystemTime) -> String {
    let seconds = match now.duration_since(SystemTime::UNIX_EPOCH) {
        Ok(d) => i128::from(d.as_secs()),
        Err(e) => {
            -(i128::from(e.duration().as_secs()) + i128::from(e.duration().subsec_nanos() != 0))
        }
    };
    let expiry = seconds + 3600;
    let mut mac = Hmac::<Sha256>::new_from_slice(key).expect("HMAC accepts variable-length keys");
    mac.update(format!("{expiry}\nsha256\nuserid/{user}\n2022-05-01").as_bytes());
    let signature = STANDARD.encode(mac.finalize().into_bytes());
    let sign =
        providerhttp::encode_query_values(&BTreeMap::from([("sign".into(), vec![signature])]));
    format!("version=2022-05-01&res=userid%2F{user}&et={expiry}&method=sha256&{sign}")
}
fn read<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    key: &str,
) -> Result<Option<T>, OneNetFailure> {
    fields.optional(key).ok_or_else(OneNetFailure::protocol)
}
fn text(fields: &ProviderFields, key: &str) -> Result<String, OneNetFailure> {
    Ok(read(fields, key)?.unwrap_or_default())
}
fn decode_detail(bytes: &[u8], key: &str, auth: &str) -> Result<DeviceDetail, OneNetFailure> {
    let wire: ProviderFields =
        serde_json::from_str(std::str::from_utf8(bytes).map_err(|_| OneNetFailure::protocol())?)
            .map_err(|_| OneNetFailure::protocol())?;
    let code = read::<i64>(&wire, "code")?.ok_or_else(OneNetFailure::protocol)?;
    let data = read::<ProviderFields>(&wire, "data")?.unwrap_or_default();
    let product_id = text(&data, "pid")?;
    let device_name = text(&data, "name")?;
    let status = read::<i64>(&data, "status")?;
    let description = text(&data, "desc")?;
    let create_time = text(&data, "create_time")?;
    let last_online_time = text(&data, "last_time")?;
    if code != 0 {
        return Err(OneNetFailure::Branch(
            "providerRejected",
            FailureKind::ProviderRejection,
        ));
    }
    let status = status
        .filter(|s| (0..=2).contains(s))
        .ok_or_else(OneNetFailure::protocol)?;
    if product_id.is_empty()
        || device_name.is_empty()
        || [
            &product_id,
            &device_name,
            &description,
            &create_time,
            &last_online_time,
        ]
        .iter()
        .any(|v| v.contains(key) || v.contains(auth))
    {
        return Err(OneNetFailure::protocol());
    }
    Ok(DeviceDetail {
        product_id,
        device_name,
        status,
        description,
        create_time,
        last_online_time,
    })
}
