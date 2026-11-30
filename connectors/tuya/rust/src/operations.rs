// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, DeviceDetail, GetDeviceDetailsInput, generated_definitions,
    provider_fields::ProviderFields,
};

use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::fmt::Write;

use std::{sync::Arc, time::SystemTime};

/// Obtains a project token and reads metadata for a linked device.
pub struct GetDeviceDetailsOperation(pub(crate) Arc<Client>);
impl Query for GetDeviceDetailsOperation {
    type Input = GetDeviceDetailsInput;
    type Output = DeviceDetail;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDeviceDetails::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.read_device(call, input) {
            Ok(detail) => QueryAttempt::branch("found", detail, Receipt::default(), None),
            Err(TuyaFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "tuya",
                    "getDeviceDetails",
                    "Tuya device detail query requires another attempt",
                ),
                delay,
            ),
            Err(TuyaFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                DeviceDetail::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "tuya",
                    "getDeviceDetails",
                    "Tuya device detail query could not be completed",
                )),
            ),
        }
    }
}
/// Bind getDeviceDetails to its typed Step input and branches.
pub fn new_get_device_details_step<I>(
    config: QueryStepConfig<I, GetDeviceDetailsOperation>,
) -> Result<QueryStep<I, GetDeviceDetailsOperation>, ValidationError> {
    if config.connection.provider != "tuya" {
        return Err(ValidationError::new("Tuya connection provider differs"));
    }
    QueryStep::new(config)
}
enum TuyaFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl TuyaFailure {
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
    fn read_device(
        &self,
        call: &Call<'_>,
        input: &GetDeviceDetailsInput,
    ) -> Result<DeviceDetail, TuyaFailure> {
        if !(1..=128).contains(&input.device_id.len())
            || !input
                .device_id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'-' | b'_'))
        {
            return Err(TuyaFailure::Branch("defect", FailureKind::Validation));
        }
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| TuyaFailure::invalid_credentials())?;
        if !valid(keys.client_id.reveal()) || !valid(keys.client_secret.reveal()) {
            return Err(TuyaFailure::invalid_credentials());
        }
        let token_wire = self.signed_get(&keys, "/v1.0/token?grant_type=1", "")?;
        let token_result = read::<ProviderFields>(&token_wire, "result")?.unwrap_or_default();
        let token = text(&token_result, "access_token")?;
        let expiry = integer(&token_result, "expire_time")?;
        check_success(&token_wire, true)?;
        if !valid(&token) || expiry <= 0 {
            return Err(TuyaFailure::protocol());
        }
        let device_wire =
            self.signed_get(&keys, &format!("/v1.0/devices/{}", input.device_id), &token)?;
        let result = read::<ProviderFields>(&device_wire, "result")?.unwrap_or_default();
        let online = read::<bool>(&result, "online")?;
        let detail = DeviceDetail {
            device_id: text(&result, "id")?,
            name: text(&result, "name")?,
            online: online.unwrap_or_default(),
            category: text(&result, "category")?,
            product_id: text(&result, "product_id")?,
            created_at_unix: integer(&result, "create_time")?,
            updated_at_unix: integer(&result, "update_time")?,
        };
        check_success(&device_wire, false)?;
        if detail.device_id != input.device_id
            || detail.name.is_empty()
            || online.is_none()
            || detail.created_at_unix < 0
            || detail.updated_at_unix < 0
        {
            return Err(TuyaFailure::protocol());
        }
        Ok(detail)
    }
    fn signed_get(
        &self,
        keys: &crate::Credentials,
        path: &str,
        token: &str,
    ) -> Result<ProviderFields, TuyaFailure> {
        const EMPTY_SHA256: &str =
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        let bytes = (self.nonce)().ok_or_else(TuyaFailure::unavailable)?;
        let mut nonce = String::with_capacity(32);
        for byte in bytes {
            write!(nonce, "{byte:02x}").expect("write to String");
        }
        let timestamp = match (self.clock)().duration_since(SystemTime::UNIX_EPOCH) {
            Ok(value) => value.as_millis() as i128,
            Err(before) => -(before.duration().as_nanos().div_ceil(1_000_000) as i128),
        };
        let id = keys.client_id.reveal();
        let mut mac = Hmac::<Sha256>::new_from_slice(keys.client_secret.reveal().as_bytes())
            .expect("HMAC accepts variable-length keys");
        mac.update(
            format!("{id}{token}{timestamp}{nonce}GET\n{EMPTY_SHA256}\n\n{path}").as_bytes(),
        );
        let signature = format!("{:X}", mac.finalize().into_bytes());
        let mut request = ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
            .header("Client_id", id)
            .header("T", timestamp.to_string())
            .header("Nonce", &nonce)
            .header("Sign_method", "HMAC-SHA256")
            .header("Sign", &signature)
            .header("Accept", "application/json");
        if !token.is_empty() {
            request = request.header("Access_token", token);
        }
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| TuyaFailure::unavailable())?;
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        match status {
            429 => return Err(TuyaFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(TuyaFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|err| match err {
                ProviderHttpError::BodyTooLarge(_) => {
                    TuyaFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => TuyaFailure::unavailable(),
            })?;
        if status == 404 && !token.is_empty() {
            return Err(TuyaFailure::Branch("notFound", FailureKind::NotFound));
        }
        if status != 200 {
            return Err(TuyaFailure::Branch(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
            ));
        }
        serde_json::from_str(&String::from_utf8_lossy(&body)).map_err(|_| TuyaFailure::protocol())
    }
}
fn valid(value: &str) -> bool {
    (1..=512).contains(&value.len()) && value.bytes().all(|b| b.is_ascii_graphic())
}
fn read<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    key: &str,
) -> Result<Option<T>, TuyaFailure> {
    fields.optional(key).ok_or_else(TuyaFailure::protocol)
}
fn text(fields: &ProviderFields, key: &str) -> Result<String, TuyaFailure> {
    Ok(read(fields, key)?.unwrap_or_default())
}
fn integer(fields: &ProviderFields, key: &str) -> Result<i64, TuyaFailure> {
    Ok(read(fields, key)?.unwrap_or_default())
}
fn check_success(wire: &ProviderFields, token: bool) -> Result<(), TuyaFailure> {
    let success = read::<bool>(wire, "success")?.ok_or_else(TuyaFailure::protocol)?;
    let code = integer(wire, "code")?;
    if success {
        return Ok(());
    }
    Err(match code {
        500 | 1010 => TuyaFailure::unavailable(),
        1000 if !token => TuyaFailure::Branch("notFound", FailureKind::NotFound),
        _ => TuyaFailure::Branch(
            "providerRejected",
            if token {
                FailureKind::Authentication
            } else {
                FailureKind::ProviderRejection
            },
        ),
    })
}
