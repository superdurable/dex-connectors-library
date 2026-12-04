// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, IAMUser, ListUsersInput, ListUsersOutput, generated_definitions,
    provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use hmac::{Hmac, Mac};
use sha2::Sha256;
use std::collections::BTreeMap;

use std::{sync::Arc, time::SystemTime};

/// Reads one bounded KingsoftCloud directory page with fresh signing credentials.
pub struct ListUsersOperation(pub(crate) Arc<Client>);
impl Query for ListUsersOperation {
    type Input = ListUsersInput;
    type Output = ListUsersOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListUsers::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.list_page(call, input) {
            Ok(page) => QueryAttempt::branch("listed", page, Receipt::default(), None),
            Err(KingsoftCloudFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "kingsoftcloud",
                    "listUsers",
                    "KingsoftCloud IAM user listing requires another attempt",
                ),
                delay,
            ),
            Err(KingsoftCloudFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                ListUsersOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "kingsoftcloud",
                    "listUsers",
                    "KingsoftCloud IAM user listing could not be completed",
                )),
            ),
        }
    }
}
/// Bind listUsers to its typed Step input and branches.
pub fn new_list_users_step<I>(
    config: QueryStepConfig<I, ListUsersOperation>,
) -> Result<QueryStep<I, ListUsersOperation>, ValidationError> {
    if config.connection.provider != "kingsoftcloud" {
        return Err(ValidationError::new(
            "KingsoftCloud connection provider differs",
        ));
    }
    QueryStep::new(config)
}
enum KingsoftCloudFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl KingsoftCloudFailure {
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
        input: &ListUsersInput,
    ) -> Result<ListUsersOutput, KingsoftCloudFailure> {
        if !(0..=100).contains(&input.max_items)
            || input.marker.len() > 320
            || input.marker.trim() != input.marker
        {
            return Err(KingsoftCloudFailure::Branch(
                "defect",
                FailureKind::Validation,
            ));
        }
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| KingsoftCloudFailure::invalid_credentials())?;
        let id = keys.access_key_id.reveal();
        let secret = keys.secret_access_key.reveal();
        if [id, secret].iter().any(|key| {
            key.is_empty() || key.len() > 512 || !key.bytes().all(|b| (33..=126).contains(&b))
        }) {
            return Err(KingsoftCloudFailure::invalid_credentials());
        }
        let timestamp = chrono::DateTime::<chrono::Utc>::from((self.clock)())
            .to_rfc3339_opts(chrono::SecondsFormat::Secs, true);
        let mut params = BTreeMap::from([
            ("Accesskey".into(), vec![id.to_owned()]),
            ("Action".into(), vec!["ListUsers".into()]),
            ("Region".into(), vec![self.region.clone()]),
            ("Service".into(), vec![self.service.clone()]),
            ("Version".into(), vec!["2015-11-01".into()]),
            ("Timestamp".into(), vec![timestamp]),
            ("SignatureMethod".into(), vec!["HMAC-SHA256".into()]),
            ("SignatureVersion".into(), vec!["1.0".into()]),
            (
                "MaxItems".into(),
                vec![
                    if input.max_items == 0 {
                        100
                    } else {
                        input.max_items
                    }
                    .to_string(),
                ],
            ),
        ]);
        if !input.marker.is_empty() {
            params.insert("Marker".into(), vec![input.marker.clone()]);
        }
        let mut mac = Hmac::<Sha256>::new_from_slice(secret.as_bytes())
            .expect("HMAC accepts variable-length keys");
        mac.update(canonical_query(&params).as_bytes());
        params.insert(
            "Signature".into(),
            vec![hex::encode(mac.finalize().into_bytes())],
        );
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{}/?{}", self.base_url, canonical_query(&params)),
        )
        .header("Accept", "application/json");
        decode_page(&self.fetch(&request)?)
    }
    fn fetch(&self, request: &ProviderHttpRequest) -> Result<ProviderFields, KingsoftCloudFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| KingsoftCloudFailure::unavailable())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        match response.status() {
            429 => return Err(KingsoftCloudFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => {
                return Err(KingsoftCloudFailure::Retry(
                    FailureKind::Availability,
                    delay,
                ));
            }
            _ => {}
        }
        if response.status() != 200 {
            return Err(KingsoftCloudFailure::Branch(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        let bytes = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|error| match error {
                ProviderHttpError::BodyTooLarge(_) => {
                    KingsoftCloudFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => KingsoftCloudFailure::unavailable(),
            })?;
        let wire = serde_json::from_str(&String::from_utf8_lossy(&bytes))
            .map_err(|_| KingsoftCloudFailure::protocol())?;
        Ok(wire)
    }
}
fn canonical_query(parameters: &BTreeMap<String, Vec<String>>) -> String {
    providerhttp::encode_query_values(parameters).replace('+', "%20")
}
fn decode_page(wire: &ProviderFields) -> Result<ListUsersOutput, KingsoftCloudFailure> {
    let invalid = KingsoftCloudFailure::protocol;
    let page: ProviderFields = wire
        .optional("listuserresult")
        .flatten()
        .ok_or_else(invalid)?;
    let container: ProviderFields = page.optional("users").flatten().ok_or_else(invalid)?;
    let members: Vec<ProviderFields> = default_field(&container, "member")?;
    let has_more: bool = default_field(&page, "istruncated")?;
    let marker: String = default_field(&page, "marker")?;
    if members.len() > 100 || (has_more && marker.is_empty()) {
        return Err(invalid());
    }
    let mut users = Vec::with_capacity(members.len());
    for member in members {
        let user_id: String = default_field(&member, "userid")?;
        let user_name: String = default_field(&member, "username")?;
        if user_id.is_empty() || user_name.is_empty() {
            return Err(invalid());
        }
        users.push(IAMUser { user_id, user_name });
    }
    Ok(ListUsersOutput {
        users,
        has_more,
        next_marker: if has_more { marker } else { String::new() },
    })
}
fn default_field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    key: &str,
) -> Result<T, KingsoftCloudFailure> {
    wire.optional(key)
        .map(Option::unwrap_or_default)
        .ok_or_else(KingsoftCloudFailure::protocol)
}
