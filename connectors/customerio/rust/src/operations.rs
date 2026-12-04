// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions as definitions, models::*, responses};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};
/// Look up workspace customer IDs by email.
pub struct GetCustomersByEmailOperation(pub(crate) Arc<Client>);
impl Query for GetCustomersByEmailOperation {
    type Input = GetCustomersByEmailInput;
    type Output = CustomerLookupPage;
    fn definition(&self) -> QueryDefinition {
        definitions::GetCustomersByEmail::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getCustomersByEmail",
            responses::valid_email(&input.email).then(|| {
                format!(
                    "/v1/customers?{}",
                    form_urlencoded::Serializer::new(String::new())
                        .append_pair("email", &input.email)
                        .finish()
                )
            }),
            "found",
            |body| responses::customers(body, &input.email),
        )
    }
}
/// Bind the GetCustomersByEmail query to the Customer.io connection and configured branches.
pub fn new_get_customers_by_email_step<I>(
    config: QueryStepConfig<I, GetCustomersByEmailOperation>,
) -> Result<QueryStep<I, GetCustomersByEmailOperation>, ValidationError> {
    if config.connection.provider != "customerio" {
        return Err(ValidationError::new(
            "Customer.io connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read the selected campaign.
pub struct GetCampaignOperation(pub(crate) Arc<Client>);
impl Query for GetCampaignOperation {
    type Input = GetCampaignInput;
    type Output = CampaignSummary;
    fn definition(&self) -> QueryDefinition {
        definitions::GetCampaign::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getCampaign",
            (input.campaign_id > 0).then(|| format!("/v1/campaigns/{}", input.campaign_id)),
            "found",
            responses::get_campaign,
        )
    }
}
/// Bind the GetCampaign query to the Customer.io connection and configured branches.
pub fn new_get_campaign_step<I>(
    config: QueryStepConfig<I, GetCampaignOperation>,
) -> Result<QueryStep<I, GetCampaignOperation>, ValidationError> {
    if config.connection.provider != "customerio" {
        return Err(ValidationError::new(
            "Customer.io connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// List workspace campaigns.
pub struct ListCampaignsOperation(pub(crate) Arc<Client>);
impl Query for ListCampaignsOperation {
    type Input = ListCampaignsInput;
    type Output = CampaignsPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListCampaigns::definition()
    }
    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "listCampaigns",
            Some("/v1/campaigns".to_owned()),
            "listed",
            responses::campaigns,
        )
    }
}
/// Bind the ListCampaigns query to the Customer.io connection and configured branches.
pub fn new_list_campaigns_step<I>(
    config: QueryStepConfig<I, ListCampaignsOperation>,
) -> Result<QueryStep<I, ListCampaignsOperation>, ValidationError> {
    if config.connection.provider != "customerio" {
        return Err(ValidationError::new(
            "Customer.io connection provider differs",
        ));
    }
    QueryStep::new(config)
}
/// Read campaign metrics for a UTC window.
pub struct GetCampaignMetricsOperation(pub(crate) Arc<Client>);
impl Query for GetCampaignMetricsOperation {
    type Input = GetCampaignMetricsInput;
    type Output = CampaignMetrics;
    fn definition(&self) -> QueryDefinition {
        definitions::GetCampaignMetrics::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read(
            call,
            "getCampaignMetrics",
            responses::metrics_path(input),
            "found",
            |body| responses::metrics(body, input.campaign_id),
        )
    }
}
/// Bind the GetCampaignMetrics query to the Customer.io connection and configured branches.
pub fn new_get_campaign_metrics_step<I>(
    config: QueryStepConfig<I, GetCampaignMetricsOperation>,
) -> Result<QueryStep<I, GetCampaignMetricsOperation>, ValidationError> {
    if config.connection.provider != "customerio" {
        return Err(ValidationError::new(
            "Customer.io connection provider differs",
        ));
    }
    QueryStep::new(config)
}
impl Client {
    fn read<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        happy: &str,
        decode: impl FnOnce(&[u8]) -> Option<T>,
    ) -> QueryAttempt<T> {
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                T::default(),
                Receipt::default(),
                Some(Failure::new(kind, "customerio", operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "customerio", operation, message), delay)
        };
        let Some(path) = path else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Invalid Customerio filters",
            );
        };
        let mut response = match self.send(call, &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "Customerio credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, "Customerio request failed", 0.0),
        };
        let status = response.status();
        if status == 429 || status == 408 || status >= 500 {
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            return retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                "Customer.io temporarily unavailable",
                delay,
            );
        }
        if status == 404 && matches!(operation, "getCampaign" | "getCampaignMetrics") {
            return branch(
                "notFound",
                FailureKind::NotFound,
                "Customer.io campaign was not found",
            );
        }
        if status != 200 {
            return branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Customer.io rejected the request",
            );
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => match decode(&body) {
                Some(output) => QueryAttempt::branch(happy, output, Receipt::default(), None),
                None => branch(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Invalid Customer.io response",
                ),
            },
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "Customer.io response exceeded limit",
            ),
            Err(_) => retry(
                FailureKind::Transport,
                "Customer.io response interrupted",
                0.0,
            ),
        }
    }
}
