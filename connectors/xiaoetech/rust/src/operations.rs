// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, GoodsCategory, ListRootGoodsCategoriesInput,
    ListRootGoodsCategoriesOutput, generated_definitions, provider_fields::ProviderFields,
};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use sha2::Digest;
use sha2::Sha256;
use std::{sync::Arc, time::SystemTime};

/// Reads the authorized XiaoeTech store using application credentials.
pub struct ListRootGoodsCategoriesOperation(pub(crate) Arc<Client>);
impl Query for ListRootGoodsCategoriesOperation {
    type Input = ListRootGoodsCategoriesInput;
    type Output = ListRootGoodsCategoriesOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListRootGoodsCategories::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.0.root_categories(call) {
            Ok(categories) => QueryAttempt::branch("listed", categories, Receipt::default(), None),
            Err(XiaoeTechFailure::Retry(kind, delay)) => QueryAttempt::retry(
                Failure::new(
                    kind,
                    "xiaoetech",
                    "listRootGoodsCategories",
                    "XiaoeTech category query requires another attempt",
                ),
                delay,
            ),
            Err(XiaoeTechFailure::Branch(branch, kind)) => QueryAttempt::branch(
                branch,
                ListRootGoodsCategoriesOutput::default(),
                Receipt::default(),
                Some(Failure::new(
                    kind,
                    "xiaoetech",
                    "listRootGoodsCategories",
                    "XiaoeTech category query could not be completed",
                )),
            ),
        }
    }
}
/// Bind listRootGoodsCategories to its typed Step input and branches.
pub fn new_list_root_goods_categories_step<I>(
    config: QueryStepConfig<I, ListRootGoodsCategoriesOperation>,
) -> Result<QueryStep<I, ListRootGoodsCategoriesOperation>, ValidationError> {
    if config.connection.provider != "xiaoetech" {
        return Err(ValidationError::new(
            "XiaoeTech connection provider differs",
        ));
    }
    QueryStep::new(config)
}
enum XiaoeTechFailure {
    Retry(FailureKind, f64),
    Branch(&'static str, FailureKind),
}
impl XiaoeTechFailure {
    fn protocol() -> Self {
        Self::Branch("invalidResponse", FailureKind::Protocol)
    }
    fn transport() -> Self {
        Self::Retry(FailureKind::Availability, 0.0)
    }
    fn invalid_credentials() -> Self {
        Self::Branch("defect", FailureKind::Authentication)
    }
}
pub(super) struct AccessToken {
    fingerprint: [u8; 32],
    access: dex_connectors_sdk::SecretString,
    refresh_at: std::time::Instant,
}
impl Client {
    fn root_categories(
        &self,
        call: &Call<'_>,
    ) -> Result<ListRootGoodsCategoriesOutput, XiaoeTechFailure> {
        let keys = self
            .credentials
            .resolve(call)
            .map_err(|_| XiaoeTechFailure::invalid_credentials())?;
        if !opaque(&keys.client_id) || !opaque(keys.secret_key.reveal()) || !opaque(&keys.app_id) {
            return Err(XiaoeTechFailure::invalid_credentials());
        }
        let token = self.access_token(&keys)?;
        let request = ProviderHttpRequest::new(
            "POST",
            format!("{}/xe.goods.category.list/2.0.0", self.base_url),
        )
        .header("Content-Type", "application/json")
        .header("Accept", "application/json")
        .body(
            serde_json::json!({"access_token":token.reveal(),"parent_id":0})
                .to_string()
                .into_bytes(),
        );
        let wire = self.fetch(&request, false)?;
        let code: i64 = wire.value("code").ok_or_else(XiaoeTechFailure::protocol)?;
        let rows: Option<Vec<Option<ProviderFields>>> = wire
            .optional("data")
            .ok_or_else(XiaoeTechFailure::protocol)?;
        if code == 0 && rows.as_ref().is_none_or(|items| items.len() > 1000) {
            return Err(XiaoeTechFailure::protocol());
        }
        let mut categories = Vec::new();
        for row in rows.unwrap_or_default() {
            let item = row.unwrap_or_default();
            let row = &item;
            let id: i64 = field(row, "id")?;
            let title: String = field(row, "title")?;
            let children: Option<i64> = row
                .optional("has_children")
                .ok_or_else(XiaoeTechFailure::protocol)?;
            let parent: Option<i64> = row
                .optional("parent_id")
                .ok_or_else(XiaoeTechFailure::protocol)?;
            if code == 0
                && (id <= 0
                    || title.trim().is_empty()
                    || title.len() > 512
                    || !matches!(children, Some(0 | 1))
                    || parent != Some(0))
            {
                return Err(XiaoeTechFailure::protocol());
            }
            categories.push(GoodsCategory {
                id,
                title,
                has_children: children == Some(1),
            });
        }
        if code == 2008 {
            let mut cached = self
                .token
                .lock()
                .map_err(|_| XiaoeTechFailure::transport())?;
            if cached
                .as_ref()
                .is_some_and(|previous| previous.access.reveal() == token.reveal())
            {
                *cached = None;
            }
        }
        if code != 0 {
            return Err(provider_failure(code, true));
        }
        Ok(ListRootGoodsCategoriesOutput { categories })
    }
    fn access_token(
        &self,
        keys: &Credentials,
    ) -> Result<dex_connectors_sdk::SecretString, XiaoeTechFailure> {
        let fingerprint: [u8; 32] = Sha256::new()
            .chain_update(&keys.client_id)
            .chain_update([0])
            .chain_update(keys.secret_key.reveal())
            .chain_update([0])
            .chain_update(&keys.app_id)
            .finalize()
            .into();
        let mut cached = self
            .token
            .lock()
            .map_err(|_| XiaoeTechFailure::transport())?;
        if let Some(token) = cached.as_ref()
            && token.fingerprint == fingerprint
            && std::time::Instant::now() < token.refresh_at
        {
            return Ok(token.access.clone());
        }
        let mut parameters = form_urlencoded::Serializer::new(String::new());
        parameters
            .append_pair("app_id", &keys.app_id)
            .append_pair("client_id", &keys.client_id)
            .append_pair("secret_key", keys.secret_key.reveal())
            .append_pair("grant_type", "client_credential");
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{}/token?{}", self.base_url, parameters.finish()),
        )
        .header("Accept", "application/json");
        let wire = self.fetch(&request, true)?;
        let code: i64 = wire.value("code").ok_or_else(XiaoeTechFailure::protocol)?;
        let data: ProviderFields = field(&wire, "data")?;
        let token: String = field(&data, "access_token")?;
        let expires: i64 = field(&data, "expires_in")?;
        if code != 0 {
            return Err(provider_failure(code, false));
        }
        if !opaque(&token) || !(600..=86400).contains(&expires) {
            return Err(XiaoeTechFailure::protocol());
        }
        let access = dex_connectors_sdk::SecretString::new(token);
        *cached = Some(AccessToken {
            fingerprint,
            access: access.clone(),
            refresh_at: std::time::Instant::now()
                + std::time::Duration::from_secs((expires - 300) as u64),
        });
        Ok(access)
    }
    fn fetch(
        &self,
        request: &ProviderHttpRequest,
        is_token: bool,
    ) -> Result<ProviderFields, XiaoeTechFailure> {
        let mut response = self
            .http
            .send_traced(request)
            .map_err(|_| XiaoeTechFailure::transport())?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let status = response.status();
        match status {
            429 => return Err(XiaoeTechFailure::Retry(FailureKind::RateLimit, delay)),
            408 | 500.. => {
                return Err(XiaoeTechFailure::Retry(
                    FailureKind::Availability,
                    if is_token { 0.0 } else { delay },
                ));
            }
            _ => {}
        }
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes)
            .map_err(|err| match err {
                ProviderHttpError::BodyTooLarge(_) => {
                    XiaoeTechFailure::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => XiaoeTechFailure::transport(),
            })?;
        if status != 200 {
            return Err(XiaoeTechFailure::Branch(
                "providerRejected",
                if is_token || status == 401 {
                    FailureKind::Authentication
                } else if status == 403 {
                    FailureKind::Authorization
                } else {
                    FailureKind::ProviderRejection
                },
            ));
        }
        serde_json::from_str(&String::from_utf8_lossy(&body))
            .map_err(|_| XiaoeTechFailure::protocol())
    }
}
fn field<T: serde::de::DeserializeOwned + Default>(
    wire: &ProviderFields,
    name: &str,
) -> Result<T, XiaoeTechFailure> {
    wire.optional(name)
        .map(Option::unwrap_or_default)
        .ok_or_else(XiaoeTechFailure::protocol)
}
fn opaque(value: &str) -> bool {
    !value.is_empty() && value.len() <= 512 && value.bytes().all(|b| (33..=126).contains(&b))
}
fn provider_failure(code: i64, category: bool) -> XiaoeTechFailure {
    match code {
        1001 => XiaoeTechFailure::Retry(FailureKind::Availability, 0.0),
        1002 => XiaoeTechFailure::protocol(),
        2053 | 2054 => XiaoeTechFailure::Retry(FailureKind::RateLimit, 0.0),
        2008 if category => XiaoeTechFailure::Retry(FailureKind::Authentication, 0.0),
        2001..=2006 | 2008 | 2020 => {
            XiaoeTechFailure::Branch("providerRejected", FailureKind::Authentication)
        }
        2017 | 2051 => XiaoeTechFailure::Branch("providerRejected", FailureKind::Authorization),
        _ => XiaoeTechFailure::Branch("providerRejected", FailureKind::ProviderRejection),
    }
}
