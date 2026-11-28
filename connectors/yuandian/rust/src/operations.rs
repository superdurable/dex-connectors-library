// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// Read selected business registration facts for one company.
pub struct GetCompanyProfileOperation(pub(crate) Arc<Client>);
impl Query for GetCompanyProfileOperation {
    type Input = GetCompanyProfileInput;
    type Output = GetCompanyProfileOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetCompanyProfile::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        let failure = |kind, message| Failure::new(kind, "yuandian", "getCompanyProfile", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetCompanyProfileOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Yuandian request failed"), delay);
        if input.credit_code.len() != 18
            || !input
                .credit_code
                .bytes()
                .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit())
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid company identifier",
            );
        }
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([(
            "tyshxydm".into(),
            vec![input.credit_code.clone()],
        )]));
        let path = format!("/open/rh_company_detail?{query}");
        let mut response = match self.0.send(call, &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return failed(
                    "defect",
                    FailureKind::Authentication,
                    "Connection credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        if status == 429 {
            return retry(FailureKind::RateLimit, delay);
        }
        if status == 408 || status >= 500 {
            return retry(FailureKind::Availability, delay);
        }
        if status != 200 {
            return failed(
                "providerRejected",
                match status {
                    403 => FailureKind::Authorization,
                    401 => FailureKind::Authentication,
                    _ => FailureKind::ProviderRejection,
                },
                "Yuandian rejected the lookup",
            );
        }
        let body = match providerhttp::read_bounded_body(&mut response, self.0.max_response_bytes) {
            Ok(body) => body,
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return failed(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Response exceeded configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Availability, 0.0),
        };
        let invalid = || {
            failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid company profile",
            )
        };
        let Some(envelope) = decode(&body) else {
            return invalid();
        };
        match envelope.code {
            429 => return retry(FailureKind::RateLimit, delay),
            500.. => return retry(FailureKind::Availability, delay),
            200 => {}
            code => {
                let kind = match code {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    "Provider rejected the company lookup",
                );
            }
        }
        if envelope.profile.is_none() && envelope.message.contains("未查询到") {
            return failed("noData", FailureKind::NotFound, "No matching company");
        }
        let Some(profile) = envelope.profile else {
            return invalid();
        };
        if profile.name.is_empty()
            || profile.name.len() > 255
            || profile.registration_status.len() > 100
            || profile.industry.len() > 255
            || profile.company_type.len() > 255
            || profile.company_id.is_empty()
            || profile.company_id.len() > 255
            || profile.credit_code != input.credit_code
        {
            return invalid();
        }
        QueryAttempt::branch("found", profile, Receipt::default(), None)
    }
}
/// Bind the getCompanyProfile Query to the provider connection and its branch targets.
pub fn new_get_company_profile_step<Input>(
    config: QueryStepConfig<Input, GetCompanyProfileOperation>,
) -> Result<QueryStep<Input, GetCompanyProfileOperation>, ValidationError> {
    if config.connection.provider != "yuandian" {
        return Err(ValidationError::new("Yuandian provider differs"));
    }
    QueryStep::new(config)
}

struct CompanyResponse {
    code: i64,
    profile: Option<GetCompanyProfileOutput>,
    message: String,
}

fn decode(body: &[u8]) -> Option<CompanyResponse> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = serde_json::from_str(wire.0.get("code")?.get()).ok()?;
    let data: Option<ProviderFields> =
        serde_json::from_str(wire.0.get("data").map_or("null", |raw| raw.get())).ok()?;
    let profile = if let Some(data) = data {
        Some(GetCompanyProfileOutput {
            company_id: text(&data, "企业id")?,
            name: text(&data, "企业名称")?,
            registration_status: text(&data, "经营状态")?,
            credit_code: text(&data, "统一社会信用代码")?,
            industry: text(&data, "行业")?,
            company_type: text(&data, "企业类型")?,
        })
    } else {
        None
    };
    Some(CompanyResponse {
        code,
        profile,
        message: text(&wire, "message")?,
    })
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
