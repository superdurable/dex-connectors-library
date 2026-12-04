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
        let failure =
            |kind, message| Failure::new(kind, "tianyancha", "getCompanyProfile", message);
        let failed = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                GetCompanyProfileOutput::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry =
            |kind, delay| QueryAttempt::retry(failure(kind, "Tianyancha request failed"), delay);
        if input.keyword.is_empty()
            || input.keyword.trim() != input.keyword
            || input.keyword.len() > 255
            || input.keyword.contains(['\r', '\n', '\0'])
        {
            return failed(
                "defect",
                FailureKind::Validation,
                "Invalid company identifier",
            );
        }
        let query = providerhttp::encode_query_values(&std::collections::BTreeMap::from([(
            "keyword".into(),
            vec![input.keyword.clone()],
        )]));
        let path = format!("/services/v4/open/baseinfoV3?{query}");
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
                "Tianyancha rejected the lookup",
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
            300000 => return failed("noData", FailureKind::NotFound, "No matching company"),
            300004 => return retry(FailureKind::RateLimit, delay),
            300001 | 300012 => return retry(FailureKind::Availability, delay),
            0 => {}
            code => {
                let kind = match code {
                    300002 | 300003 | 300009 => FailureKind::Authentication,
                    300005 | 300011 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                };
                return failed(
                    "providerRejected",
                    kind,
                    "Provider rejected the company lookup",
                );
            }
        }
        let Some(profile) = envelope.profile else {
            return invalid();
        };
        if profile.name.is_empty()
            || profile.name.len() > 255
            || profile.registration_status.len() > 100
            || profile.industry.len() > 255
            || profile.company_type.len() > 255
            || profile.company_id <= 0
            || profile.credit_code.len() > 100
            || profile.registered_capital.len() > 100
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
    if config.connection.provider != "tianyancha" {
        return Err(ValidationError::new("Tianyancha provider differs"));
    }
    QueryStep::new(config)
}

struct CompanyResponse {
    code: i64,
    profile: Option<GetCompanyProfileOutput>,
}

fn decode(body: &[u8]) -> Option<CompanyResponse> {
    let wire: ProviderFields = serde_json::from_str(&String::from_utf8_lossy(body)).ok()?;
    let code = serde_json::from_str(wire.0.get("error_code")?.get()).ok()?;
    let data: Option<ProviderFields> =
        serde_json::from_str(wire.0.get("result").map_or("null", |raw| raw.get())).ok()?;
    let profile = if let Some(data) = data {
        Some(GetCompanyProfileOutput {
            company_id: serde_json::from_str::<Option<i64>>(
                data.0.get("id").map_or("null", |raw| raw.get()),
            )
            .ok()?
            .unwrap_or_default(),
            name: text(&data, "name")?,
            registration_status: text(&data, "regstatus")?,
            credit_code: text(&data, "creditcode")?,
            industry: text(&data, "industry")?,
            registered_capital: text(&data, "regcapital")?,
            company_type: text(&data, "companyorgtype")?,
        })
    } else {
        None
    };
    Some(CompanyResponse { code, profile })
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    match fields.0.get(key).map(|value| value.get()) {
        None | Some("null") => Some(String::new()),
        Some(value) => serde_json::from_str(value).ok(),
    }
}
