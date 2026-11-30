// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, ListStoresInput, Store, StoreList, generated_definitions,
    provider_fields::ProviderFields,
};
use aes::cipher::{BlockCipherEncrypt, KeyInit};
use base64::{Engine, engine::general_purpose::STANDARD};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use md5::{Digest, Md5};
use sha2::Sha256;
use std::collections::BTreeMap;

use std::{sync::Arc, time::SystemTime};

/// Lists authorized stores using a cached token and a newly signed request.
pub struct ListStoresOperation(pub(crate) Arc<Client>);
impl Query for ListStoresOperation {
    type Input = ListStoresInput;
    type Output = StoreList;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListStores::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.read_stores(call, input) {
            Ok(stores) => QueryAttempt::branch("listed", stores, Receipt::default(), None),
            Err(LingxingFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "lingxing",
                    "listStores",
                    "Lingxing authorized store listing requires another attempt",
                ),
                delay,
            ),
            Err(LingxingFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                StoreList::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "lingxing",
                    "listStores",
                    "Lingxing authorized store listing could not be completed",
                )),
            ),
        }
    }
}
/// Bind listStores to its typed Step input and branches.
pub fn new_list_stores_step<I>(
    config: QueryStepConfig<I, ListStoresOperation>,
) -> Result<QueryStep<I, ListStoresOperation>, ValidationError> {
    if config.connection.provider != "lingxing" {
        return Err(ValidationError::new("Lingxing connection provider differs"));
    }
    QueryStep::new(config)
}
enum LingxingFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl LingxingFailure {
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

pub(crate) struct CachedToken {
    fingerprint: [u8; 32],
    value: String,
    expires_at: SystemTime,
}
fn printable(value: &str) -> bool {
    (1..=2048).contains(&value.len()) && value.bytes().all(|c| (33..=126).contains(&c))
}
impl Client {
    fn read_stores(
        &self,
        call: &Call<'_>,
        _: &ListStoresInput,
    ) -> Result<StoreList, LingxingFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| LingxingFailure::invalid_credentials())?;
        let id = keys.app_id.reveal();
        let secret = keys.app_secret.reveal();
        if !matches!(id.len(), 16 | 24 | 32) || !printable(id) || !printable(secret) {
            return Err(LingxingFailure::invalid_credentials());
        }
        let token = self.access_token(id, secret)?;
        let timestamp = unix_seconds((self.clock)()).to_string();
        let signature = sign(id, &token, &timestamp)?;
        let query = BTreeMap::from([
            ("app_key".into(), vec![id.to_owned()]),
            ("timestamp".into(), vec![timestamp]),
            ("sign".into(), vec![signature]),
        ]);
        let url = format!(
            "{}/erp/sc/data/seller/lists?{}",
            self.base_url,
            providerhttp::encode_query_values(&query)
        );
        let request = ProviderHttpRequest::new("GET", url)
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {token}"));
        decode_stores(&self.fetch(&request, false)?, [id, secret, token.as_str()])
    }
    fn access_token(&self, id: &str, secret: &str) -> Result<String, LingxingFailure> {
        let mut hash = Sha256::new();
        hash.update(id.as_bytes());
        hash.update([0]);
        hash.update(secret.as_bytes());
        let fingerprint: [u8; 32] = hash.finalize().into();
        let mut cache = self
            .token
            .lock()
            .map_err(|_| LingxingFailure::unavailable())?;
        if let Some(entry) = cache.as_ref()
            && entry.fingerprint == fingerprint
            && (self.clock)() < entry.expires_at
        {
            return Ok(entry.value.clone());
        }
        let boundary = uuid::Uuid::new_v4().to_string();
        let body = format!(
            "--{boundary}\r\nContent-Disposition: form-data; name=\"appId\"\r\n\r\n{id}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"appSecret\"\r\n\r\n{secret}\r\n--{boundary}--\r\n"
        );
        let request = ProviderHttpRequest::new(
            "POST",
            format!("{}/api/auth-server/oauth/access-token", self.base_url),
        )
        .header("Accept", "application/json")
        .header(
            "Content-Type",
            format!("multipart/form-data; boundary={boundary}"),
        )
        .body(body.into_bytes());
        let wire = self.fetch(&request, true)?;
        let data = read::<ProviderFields>(&wire, "data")?.unwrap_or_default();
        let token = read::<String>(&data, "access_token")?.unwrap_or_default();
        if code(&wire, "code")? != 200 {
            return Err(LingxingFailure::Branch(
                "providerRejected",
                FailureKind::Authentication,
            ));
        }
        let expiry = code(&data, "expires_in")?;
        if !printable(&token) || !(60..=86400).contains(&expiry) {
            return Err(LingxingFailure::protocol());
        }
        *cache = Some(CachedToken {
            value: token.clone(),
            fingerprint,
            expires_at: (self.clock)() + std::time::Duration::from_secs(expiry as u64 - 30),
        });
        Ok(token)
    }
    fn fetch(
        &self,
        request: &ProviderHttpRequest,
        token_request: bool,
    ) -> Result<ProviderFields, LingxingFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| LingxingFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            (self.clock)(),
        );
        let status = response.status();
        match status {
            429 => return Err(LingxingFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => {
                return Err(LingxingFailure::Retry(
                    FailureKind::Availability,
                    if token_request { 0.0 } else { delay },
                ));
            }
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    LingxingFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => LingxingFailure::unavailable(),
            })?;
        if status != 200 {
            return Err(LingxingFailure::Branch(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    400 | 404 => FailureKind::Validation,
                    _ => FailureKind::ProviderRejection,
                },
            ));
        }
        serde_json::from_str(&String::from_utf8_lossy(&body))
            .map_err(|_| LingxingFailure::protocol())
    }
}
fn unix_seconds(time: SystemTime) -> i128 {
    match time.duration_since(SystemTime::UNIX_EPOCH) {
        Ok(d) => i128::from(d.as_secs()),
        Err(e) => {
            -(i128::from(e.duration().as_secs()) + i128::from(e.duration().subsec_nanos() != 0))
        }
    }
}
fn sign(id: &str, token: &str, timestamp: &str) -> Result<String, LingxingFailure> {
    let message = format!("access_token={token}&app_key={id}&timestamp={timestamp}");
    let digest = hex::encode_upper(Md5::digest(message.as_bytes()));
    let mut padded = [16u8; 48];
    padded[..32].copy_from_slice(digest.as_bytes());
    match id.len() {
        16 => encrypt_blocks::<aes::Aes128>(id, &mut padded)?,
        24 => encrypt_blocks::<aes::Aes192>(id, &mut padded)?,
        32 => encrypt_blocks::<aes::Aes256>(id, &mut padded)?,
        _ => return Err(LingxingFailure::invalid_credentials()),
    }
    Ok(STANDARD.encode(padded))
}
fn encrypt_blocks<C>(key: &str, data: &mut [u8; 48]) -> Result<(), LingxingFailure>
where
    C: KeyInit + BlockCipherEncrypt<BlockSize = aes::cipher::consts::U16>,
{
    let cipher =
        C::new_from_slice(key.as_bytes()).map_err(|_| LingxingFailure::invalid_credentials())?;
    for bytes in data.as_chunks_mut::<16>().0 {
        cipher.encrypt_block(bytes.into());
    }
    Ok(())
}
fn read<T: serde::de::DeserializeOwned>(
    fields: &ProviderFields,
    key: &str,
) -> Result<Option<T>, LingxingFailure> {
    fields.optional(key).ok_or_else(LingxingFailure::protocol)
}
fn code(fields: &ProviderFields, key: &str) -> Result<i64, LingxingFailure> {
    let raw = fields.raw(key).ok_or_else(LingxingFailure::protocol)?;
    if raw == "null" {
        return Ok(0);
    }
    if let Ok(number) = serde_json::from_str::<i64>(raw) {
        return Ok(number);
    }
    serde_json::from_str::<String>(raw)
        .ok()
        .and_then(|s| s.parse::<i64>().ok())
        .ok_or_else(LingxingFailure::protocol)
}
fn decode_stores(wire: &ProviderFields, secrets: [&str; 3]) -> Result<StoreList, LingxingFailure> {
    let status = code(wire, "code")?;
    let data = read::<Vec<Option<ProviderFields>>>(wire, "data")?;
    if status == 0 && data.is_none() {
        return Err(LingxingFailure::protocol());
    }
    let data = data.unwrap_or_default();
    let truncated = data.len() > 200;
    let mut stores = Vec::with_capacity(data.len().min(200));
    for item in data {
        let item = item.unwrap_or_default();
        let id = read::<i64>(&item, "sid")?.unwrap_or_default();
        let state = read::<i64>(&item, "status")?;
        let name = read::<String>(&item, "name")?.unwrap_or_default();
        let region = read::<String>(&item, "region")?.unwrap_or_default();
        let country = read::<String>(&item, "country")?.unwrap_or_default();
        if status == 0 {
            let state = state
                .filter(|n| (0..=3).contains(n))
                .ok_or_else(LingxingFailure::protocol)?;
            if id <= 0 || name.is_empty() {
                return Err(LingxingFailure::protocol());
            }
            if stores.len() < 200 {
                if [&name, &region, &country]
                    .iter()
                    .any(|v| secrets.iter().any(|s| v.contains(s)))
                {
                    return Err(LingxingFailure::protocol());
                }
                stores.push(Store {
                    store_id: id,
                    status: state,
                    name,
                    country,
                    region,
                });
            }
        }
    }
    match status {
        0 => Ok(StoreList { stores, truncated }),
        3001008 => Err(LingxingFailure::Retry(FailureKind::RateLimit, 0.0)),
        _ => Err(LingxingFailure::Branch(
            "providerRejected",
            FailureKind::ProviderRejection,
        )),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn matches_go_signing_vector() {
        assert_eq!(
            sign("1234567890abcdef", "test-token", "1794592800")
                .ok()
                .as_deref(),
            Some("sOSgwueSNA5H+Po2ZvuJ1fx+fMiT6kAPHmT53l+aAtUC3sVlLAIV+Tr2nwCfD21Y")
        );
    }
    #[test]
    fn validates_stores_beyond_the_output_limit() {
        let mut rows =
            vec![serde_json::json!({"sid":9007199254740993_i64,"name":"Demo","status":1}); 201];
        let decode = |rows: &Vec<serde_json::Value>| {
            let wire: ProviderFields =
                serde_json::from_value(serde_json::json!({"code":0,"data":rows})).unwrap();
            decode_stores(&wire, ["app-id", "app-secret", "private-token"])
        };
        let stores = decode(&rows).ok().unwrap();
        assert!(stores.truncated);
        assert_eq!(stores.stores.len(), 200);
        assert_eq!(stores.stores[199].store_id, 9007199254740993);
        rows[200]["status"] = serde_json::json!(4);
        assert!(matches!(
            decode(&rows),
            Err(LingxingFailure::Branch(
                "invalidResponse",
                FailureKind::Protocol
            ))
        ));
    }
}
