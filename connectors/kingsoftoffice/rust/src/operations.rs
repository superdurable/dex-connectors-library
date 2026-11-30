// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, FileMetadata, ListFolderFilesInput, ListFolderFilesOutput,
    generated_definitions, provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, SecretString, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use sha2::{Digest, Sha256};
use std::{
    fmt::Write,
    sync::Arc,
    time::{Duration, Instant, SystemTime},
};

pub(super) struct ApplicationToken {
    fingerprint: [u8; 32],
    access: SecretString,
    refresh_at: Instant,
}
/// Reads one bounded WPS folder page after resolving the selected application's access token.
pub struct ListFolderFilesOperation(pub(crate) Arc<Client>);
impl Query for ListFolderFilesOperation {
    type Input = ListFolderFilesInput;
    type Output = ListFolderFilesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListFolderFiles::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.list_page(call, input) {
            Ok(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            Err(WpsFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "kingsoftoffice",
                    "listFolderFiles",
                    "WPS folder listing requires another attempt",
                ),
                delay,
            ),
            Err(WpsFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                ListFolderFilesOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "kingsoftoffice",
                    "listFolderFiles",
                    "WPS folder listing could not be completed",
                )),
            ),
        }
    }
}
/// Bind listFolderFiles to its typed Step input and branches.
pub fn new_list_folder_files_step<I>(
    config: QueryStepConfig<I, ListFolderFilesOperation>,
) -> Result<QueryStep<I, ListFolderFilesOperation>, ValidationError> {
    if config.connection.provider != "kingsoftoffice" {
        return Err(ValidationError::new("WPS connection provider differs"));
    }
    QueryStep::new(config)
}
enum WpsFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl WpsFailure {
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
    fn list_page(
        &self,
        call: &Call<'_>,
        input: &ListFolderFilesInput,
    ) -> Result<ListFolderFilesOutput, WpsFailure> {
        if !resource_id(&input.drive_id)
            || !resource_id(&input.parent_id)
            || !printable(&input.page_token, 2048)
        {
            return Err(WpsFailure::Branch("defect", FailureKind::Validation));
        }
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| WpsFailure::invalid_credentials())?;
        if !resource_id(&keys.app_id)
            || keys.app_key.reveal().is_empty()
            || !printable(keys.app_key.reveal(), 512)
        {
            return Err(WpsFailure::invalid_credentials());
        }
        let token = self.application_token(&keys)?;
        let mut url = format!(
            "{}/v7/drives/{}/files/{}/children?page_size={}",
            self.base_url,
            escape(&input.drive_id, true),
            escape(&input.parent_id, true),
            self.page_size
        );
        if !input.page_token.is_empty() {
            url.push_str("&page_token=");
            url.push_str(&escape(&input.page_token, false));
        }
        let mut request = ProviderHttpRequest::new("GET", url.clone())
            .header("Accept", "application/json")
            .header("Authorization", format!("Bearer {}", token.reveal()));
        if self.signing {
            let date = httpdate::fmt_http_date(SystemTime::now());
            let (_, authority_and_path) = url.split_once("://").expect("validated WPS base URL");
            let request_uri = &authority_and_path[authority_and_path
                .find('/')
                .expect("WPS folder request has a path")..];
            request = request
                .header("Content-Type", "application/json")
                .header("X-Kso-Date", &date)
                .header("X-Kso-Authorization", signature(&keys, request_uri, &date));
        }
        let (wire, delay) = self.fetch(&request)?;
        decode_page(&wire, delay, self.page_size)
    }
    fn application_token(&self, keys: &Credentials) -> Result<SecretString, WpsFailure> {
        let fingerprint: [u8; 32] = Sha256::new()
            .chain_update(&keys.app_id)
            .chain_update([0])
            .chain_update(keys.app_key.reveal())
            .finalize()
            .into();
        let mut cached = self.token.lock().map_err(|_| WpsFailure::unavailable())?;
        if let Some(token) = cached.as_ref()
            && token.fingerprint == fingerprint
            && Instant::now() < token.refresh_at
        {
            return Ok(token.access.clone());
        }
        let form = format!(
            "client_id={}&client_secret={}&grant_type=client_credentials",
            escape(&keys.app_id, false),
            escape(keys.app_key.reveal(), false)
        );
        let request = ProviderHttpRequest::new("POST", format!("{}/oauth2/token", self.base_url))
            .header("Content-Type", "application/x-www-form-urlencoded")
            .header("Accept", "application/json")
            .body(form.into_bytes());
        let (wire, _) = self.fetch(&request)?;
        let token: String = default_field(&wire, "access_token")?;
        let kind: String = default_field(&wire, "token_type")?;
        let lifetime: i64 = default_field(&wire, "expires_in")?;
        if default_field::<i64>(&wire, "code")? != 0 {
            return Err(WpsFailure::Branch(
                "providerRejected",
                FailureKind::Authentication,
            ));
        }
        if token.is_empty()
            || !providerhttp::is_header_safe_credential(&token)
            || token.contains(' ')
            || !kind.eq_ignore_ascii_case("bearer")
            || !(360..=86400).contains(&lifetime)
        {
            return Err(WpsFailure::protocol());
        }
        let access = SecretString::new(token);
        *cached = Some(ApplicationToken {
            fingerprint,
            access: access.clone(),
            refresh_at: Instant::now() + Duration::from_secs(lifetime as u64 - 300),
        });
        Ok(access)
    }
    fn fetch(&self, request: &ProviderHttpRequest) -> Result<(ProviderFields, f64), WpsFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| WpsFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            200 => {}
            429 => return Err(WpsFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => return Err(WpsFailure::Retry(FailureKind::Availability, delay)),
            status => {
                return Err(WpsFailure::Branch(
                    "providerRejected",
                    match status {
                        401 => FailureKind::Authentication,
                        403 => FailureKind::Authorization,
                        400 | 404 | 422 => FailureKind::Validation,
                        _ => FailureKind::ProviderRejection,
                    },
                ));
            }
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    WpsFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => WpsFailure::unavailable(),
            })?;
        let wire = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| WpsFailure::protocol())?;
        Ok((wire, delay))
    }
}
fn decode_page(
    wire: &ProviderFields,
    delay: f64,
    limit: usize,
) -> Result<ListFolderFilesOutput, WpsFailure> {
    let code: i64 = wire.value("code").ok_or_else(WpsFailure::protocol)?;
    let data: ProviderFields = default_field(wire, "data")?;
    let next_page_token: String = default_field(&data, "next_page_token")?;
    let rows: Option<Vec<Option<ProviderFields>>> =
        data.optional("items").ok_or_else(WpsFailure::protocol)?;
    if code == 0 && (next_page_token.len() > 2048 || rows.as_ref().is_none_or(|r| r.len() > limit))
    {
        return Err(WpsFailure::protocol());
    }
    let mut items = Vec::new();
    for row in rows.into_iter().flatten() {
        let row = row.unwrap_or_default();
        let id: String = default_field(&row, "id")?;
        let name: String = default_field(&row, "name")?;
        let file_type: String = default_field(&row, "type")?;
        let size: Option<i64> = row.optional("size").ok_or_else(WpsFailure::protocol)?;
        if code == 0 {
            let size_bytes = size.filter(|v| *v >= 0).ok_or_else(WpsFailure::protocol)?;
            if id.is_empty() || name.is_empty() || file_type.is_empty() {
                return Err(WpsFailure::protocol());
            }
            items.push(FileMetadata {
                id,
                name,
                r#type: file_type,
                size_bytes,
            });
        }
    }
    match code {
        0 => Ok(ListFolderFilesOutput {
            items,
            next_page_token,
        }),
        429000001 => Err(WpsFailure::Retry(FailureKind::RateLimit, delay)),
        _ => Err(WpsFailure::Branch(
            "providerRejected",
            match code {
                40100011 | 40100008 => FailureKind::Authentication,
                403000001 | 40300010 => FailureKind::Authorization,
                400000001 => FailureKind::QuotaExhausted,
                _ => FailureKind::ProviderRejection,
            },
        )),
    }
}
fn default_field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    key: &str,
) -> Result<T, WpsFailure> {
    wire.optional(key)
        .map(Option::unwrap_or_default)
        .ok_or_else(WpsFailure::protocol)
}
fn resource_id(s: &str) -> bool {
    !s.is_empty() && printable(s, 256) && !s.contains(['/', '?', '#'])
}
fn printable(s: &str, max: usize) -> bool {
    s.len() <= max && s.bytes().all(|b| (33..=126).contains(&b))
}
fn escape(value: &str, path: bool) -> String {
    let mut escaped = String::new();
    for b in value.bytes() {
        if b.is_ascii_alphanumeric() || b"-._~".contains(&b) || (path && b"$&+:=@".contains(&b)) {
            escaped.push(b as char)
        } else {
            write!(escaped, "%{b:02X}").expect("writing into a string")
        }
    }
    escaped
}
fn signature(keys: &Credentials, uri: &str, date: &str) -> String {
    let mut mac = Hmac::<Sha256>::new_from_slice(keys.app_key.reveal().as_bytes())
        .expect("HMAC accepts keys of any size");
    mac.update(format!("KSO-1GET{uri}application/json{date}").as_bytes());
    let mut signature = format!("KSO-1 {}:", keys.app_id);
    for b in mac.finalize().into_bytes() {
        write!(signature, "{b:02x}").expect("writing into a string")
    }
    signature
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn published_kso1_vector() {
        let keys = Credentials {
            app_id: "AK123456".into(),
            app_key: SecretString::new("sk098765"),
        };
        assert_eq!(
            signature(&keys, "/v7/test?key=value", "Mon, 02 Jan 2006 15:04:05 GMT"),
            "KSO-1 AK123456:ce8df66877175e5198c8ea1362ffddf82e4941c6f25a4ca205a1ad09d0faaf03"
        );
    }
}
