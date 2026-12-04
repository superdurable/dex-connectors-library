// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, GetStoreBasicInput, StoreBasic, generated_definitions,
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use sha2::Digest;
use sha2::Sha256;
use std::{sync::Arc, time::SystemTime};

/// Reads the authorized Weimob store using application credentials.
pub struct GetStoreBasicOperation(pub(crate) Arc<Client>);
impl Query for GetStoreBasicOperation {
    type Input = GetStoreBasicInput;
    type Output = StoreBasic;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetStoreBasic::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.store_profile(call) {
            Ok(profile) => QueryAttempt::branch("found", profile, Receipt::default(), None),
            Err(WeimobFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "weimob",
                    "getStoreBasic",
                    "Weimob store query requires another attempt",
                ),
                delay,
            ),
            Err(WeimobFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                StoreBasic::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "weimob",
                    "getStoreBasic",
                    "Weimob store query could not be completed",
                )),
            ),
        }
    }
}
/// Bind getStoreBasic to its typed Step input and branches.
pub fn new_get_store_basic_step<I>(
    config: QueryStepConfig<I, GetStoreBasicOperation>,
) -> Result<QueryStep<I, GetStoreBasicOperation>, ValidationError> {
    if config.connection.provider != "weimob" {
        return Err(ValidationError::new("Weimob connection provider differs"));
    }
    QueryStep::new(config)
}
enum WeimobFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl WeimobFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn transport() -> Self {
        Self::Retry(FailureKind::Transport, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
pub(super) struct StoreToken {
    fingerprint: [u8; 32],
    access: dex_connectors_sdk::SecretString,
    refresh_at: std::time::Instant,
}
impl Client {
    fn store_profile(&self, call: &Call<'_>) -> Result<StoreBasic, WeimobFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| WeimobFailure::invalid_credentials())?;
        if !opaque(&keys.client_id)
            || !opaque(keys.client_secret.reveal())
            || keys.shop_id.len() > 20
            || !keys.shop_id.bytes().all(|b| b.is_ascii_digit())
        {
            return Err(WeimobFailure::invalid_credentials());
        }
        let token = self.access_token(&keys)?;
        let parameters = form_urlencoded::Serializer::new(String::new())
            .append_pair("accesstoken", token.reveal())
            .finish();
        let wire = self.fetch("/apigw/bos/v2.0/info/get", &parameters, false)?;
        let code: ProviderFields = wire.value("code").ok_or_else(WeimobFailure::protocol)?;
        let status: String = field(&code, "errcode")?;
        let _: String = field(&code, "errmsg")?;
        let data: ProviderFields = field(&wire, "data")?;
        let profile = StoreBasic {
            store_id: field(&data, "bosid")?,
            name: field(&data, "bosname")?,
            logo: field(&data, "boslogo")?,
            description: field(&data, "desc")?,
        };
        if status.is_empty() {
            return Err(WeimobFailure::protocol());
        }
        if status != "0" {
            return Err(rejected());
        }
        if profile.store_id <= 0 || profile.name.is_empty() {
            return Err(WeimobFailure::protocol());
        }
        Ok(profile)
    }
    fn access_token(
        &self,
        keys: &Credentials,
    ) -> Result<dex_connectors_sdk::SecretString, WeimobFailure> {
        let fingerprint: [u8; 32] = Sha256::new()
            .chain_update(&keys.client_id)
            .chain_update([0])
            .chain_update(keys.client_secret.reveal())
            .chain_update([0])
            .chain_update(&keys.shop_id)
            .finalize()
            .into();
        let mut cached = self.token.lock().map_err(|_| WeimobFailure::transport())?;
        if let Some(token) = cached.as_ref()
            && token.fingerprint == fingerprint
            && std::time::Instant::now() < token.refresh_at
        {
            return Ok(token.access.clone());
        }
        let mut parameters = form_urlencoded::Serializer::new(String::new());
        parameters
            .append_pair("client_id", &keys.client_id)
            .append_pair("client_secret", keys.client_secret.reveal())
            .append_pair("grant_type", "client_credentials");
        if !keys.shop_id.is_empty() {
            parameters
                .append_pair("shop_id", &keys.shop_id)
                .append_pair("shop_type", "business_operation_system_id");
        }
        let wire = self.fetch("/fuwu/b/oauth2/token", &parameters.finish(), true)?;
        let token: String = field(&wire, "access_token")?;
        let expires: i64 = field(&wire, "expires_in")?;
        if !field::<String>(&wire, "error")?.is_empty() {
            return Err(rejected());
        }
        if !opaque(&token) || !(120..=604800).contains(&expires) {
            return Err(WeimobFailure::protocol());
        }
        let access = dex_connectors_sdk::SecretString::new(token);
        *cached = Some(StoreToken {
            fingerprint,
            access: access.clone(),
            refresh_at: std::time::Instant::now()
                + std::time::Duration::from_secs((expires - 60) as u64),
        });
        Ok(access)
    }
    fn fetch(
        &self,
        path: &str,
        parameters: &str,
        is_token: bool,
    ) -> Result<ProviderFields, WeimobFailure> {
        let mut request =
            ProviderHttpRequest::new("POST", format!("{}{path}?{parameters}", self.base_url))
                .header("Content-Type", "application/json; charset=utf-8")
                .body(b"{}".to_vec());
        if !is_token {
            request = request.header("Accept", "application/json");
        }
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| WeimobFailure::transport())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            429 => return Err(WeimobFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(WeimobFailure::Retry(FailureKind::Availability, delay)),
            _ => {}
        }
        if is_token && status != 200 {
            return Err(rejected());
        }
        let body = providerhttp::read_bounded_body(
            &mut response,
            if is_token {
                8192
            } else {
                self.max_response_bytes
            },
        )
        .map_err(|err| match err {
            _ if is_token => WeimobFailure::protocol(),
            ProviderHttpError::BodyTooLarge(_) => {
                WeimobFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
            }
            _ => WeimobFailure::transport(),
        })?;
        if status != 200 {
            return Err(rejected());
        }
        if is_token {
            serde_json::from_str(&String::from_utf8_lossy(&body))
        } else {
            serde_json::from_slice(&body)
        }
        .map_err(|_| WeimobFailure::protocol())
    }
}
fn field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    name: &str,
) -> Result<T, WeimobFailure> {
    wire.optional(name)
        .map(Option::unwrap_or_default)
        .ok_or_else(WeimobFailure::protocol)
}
fn opaque(value: &str) -> bool {
    !value.is_empty() && value.len() <= 4096 && value.bytes().all(|b| (33..=126).contains(&b))
}
fn rejected() -> WeimobFailure {
    WeimobFailure::Branch("providerRejected", FailureKind::ProviderRejection)
}
