// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use serde::Deserialize;
use serde_json::Value;
use std::{sync::Arc, time::SystemTime};

const PROVIDER: &str = "meta-ads-insights";
const AD_FIELDS: &str = "id,name,status,effective_status";
const INSIGHT_FIELDS: &str =
    "account_id,campaign_id,adset_id,ad_id,date_start,date_stop,impressions,clicks,spend";

/// Read one ad identity and delivery status.
pub struct GetAdOperation(pub(crate) Arc<Client>);

impl Query for GetAdOperation {
    type Input = GetAdInput;
    type Output = AdMetadata;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAd::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0
            .read_graph(call, "getAd", "found", ad_path(input), |document| {
                ad_metadata(document, &input.ad_id)
            })
    }
}

/// Bind `getAd` to a named Meta connection and its branch targets.
pub fn new_get_ad_step<I>(
    config: QueryStepConfig<I, GetAdOperation>,
) -> Result<QueryStep<I, GetAdOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Meta Ads Insights provider differs"));
    }
    QueryStep::new(config)
}

/// Read one page of ads in an account.
pub struct ListAdsOperation(pub(crate) Arc<Client>);

impl Query for ListAdsOperation {
    type Input = ListMarketingObjectsInput;
    type Output = MarketingObjectsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAds::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "listAds",
            "listed",
            collection_path(input, "ads"),
            project_collection,
        )
    }
}

/// Bind `listAds` to a named Meta connection and its branch targets.
pub fn new_list_ads_step<I>(
    config: QueryStepConfig<I, ListAdsOperation>,
) -> Result<QueryStep<I, ListAdsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Meta Ads Insights provider differs"));
    }
    QueryStep::new(config)
}

/// Read one page of ad sets in an account.
pub struct ListAdSetsOperation(pub(crate) Arc<Client>);

impl Query for ListAdSetsOperation {
    type Input = ListMarketingObjectsInput;
    type Output = MarketingObjectsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListAdSets::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "listAdSets",
            "listed",
            collection_path(input, "adsets"),
            project_collection,
        )
    }
}

/// Bind `listAdSets` to a named Meta connection and its branch targets.
pub fn new_list_ad_sets_step<I>(
    config: QueryStepConfig<I, ListAdSetsOperation>,
) -> Result<QueryStep<I, ListAdSetsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Meta Ads Insights provider differs"));
    }
    QueryStep::new(config)
}

/// Read one page of campaigns in an account.
pub struct ListCampaignsOperation(pub(crate) Arc<Client>);

impl Query for ListCampaignsOperation {
    type Input = ListMarketingObjectsInput;
    type Output = MarketingObjectsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListCampaigns::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "listCampaigns",
            "listed",
            collection_path(input, "campaigns"),
            project_collection,
        )
    }
}

/// Bind `listCampaigns` to a named Meta connection and its branch targets.
pub fn new_list_campaigns_step<I>(
    config: QueryStepConfig<I, ListCampaignsOperation>,
) -> Result<QueryStep<I, ListCampaignsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Meta Ads Insights provider differs"));
    }
    QueryStep::new(config)
}

/// Read one page of performance metrics for an ad object.
pub struct GetInsightsOperation(pub(crate) Arc<Client>);

impl Query for GetInsightsOperation {
    type Input = GetInsightsInput;
    type Output = InsightsPage;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetInsights::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        self.0.read_graph(
            call,
            "getInsights",
            "listed",
            insights_path(input),
            project_insights,
        )
    }
}

/// Bind `getInsights` to a named Meta connection and its branch targets.
pub fn new_get_insights_step<I>(
    config: QueryStepConfig<I, GetInsightsOperation>,
) -> Result<QueryStep<I, GetInsightsOperation>, ValidationError> {
    if config.connection.provider != PROVIDER {
        return Err(ValidationError::new("Meta Ads Insights provider differs"));
    }
    QueryStep::new(config)
}

impl Client {
    fn read_graph<Output: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        success: &str,
        path: Option<String>,
        project: impl FnOnce(&Value) -> Option<Output>,
    ) -> QueryAttempt<Output> {
        let failure = |kind, message| Failure::new(kind, PROVIDER, operation, message);
        let branch = |branch, kind, message| {
            QueryAttempt::branch(
                branch,
                Output::default(),
                Receipt::default(),
                Some(failure(kind, message)),
            )
        };
        let retry = |kind, message, delay| QueryAttempt::retry(failure(kind, message), delay);
        let credential_failure = || {
            branch(
                "defect",
                FailureKind::Authentication,
                "connection credentials are unavailable or invalid",
            )
        };
        let Some(path) = path else {
            return branch(
                "defect",
                FailureKind::Validation,
                "Meta query input is invalid",
            );
        };
        let token = match self.credentials.resolve(call) {
            Ok(token) if providerhttp::is_header_safe_credential(token.reveal()) => token,
            _ => return credential_failure(),
        };
        let request =
            providerhttp::ProviderHttpRequest::new("GET", format!("{}{path}", self.endpoint))
                .header("Accept", "application/json")
                .header("Authorization", format!("Bearer {}", token.reveal()))
                .header("User-Agent", "Dex Connector (https://superdurable.io)");
        let classify_http = |status, retry_after, body| match (status, body) {
            (429, _) => retry(
                FailureKind::RateLimit,
                "Meta rate limited the request",
                retry_after,
            ),
            (408 | 500.., _) => retry(
                FailureKind::Availability,
                "Meta is temporarily unavailable",
                retry_after,
            ),
            (_, Some(FailureKind::RateLimit)) => retry(
                FailureKind::RateLimit,
                "Meta rate limited the request",
                retry_after,
            ),
            (_, Some(FailureKind::Availability)) => retry(
                FailureKind::Availability,
                "Meta reported a transient error",
                retry_after,
            ),
            (404, _) => branch(
                "notFound",
                FailureKind::NotFound,
                "Meta did not find the resource",
            ),
            _ => branch(
                "providerRejected",
                FailureKind::ProviderRejection,
                "Meta rejected the request",
            ),
        };
        let mut response = match self.http.send_traced(&request) {
            Ok(reply) => reply,
            Err(providerhttp::ProviderHttpError::Transport(error)) => {
                if let Some(status) = error.status.filter(|status| *status != 200) {
                    let delay = providerhttp::parse_retry_after(
                        error.retry_after().unwrap_or(""),
                        SystemTime::now(),
                    );
                    return classify_http(status, delay, None);
                }
                return retry(FailureKind::Transport, "Meta request failed", 0.0);
            }
            Err(_) => return retry(FailureKind::Transport, "Meta request failed", 0.0),
        };
        let status = response.status();
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            SystemTime::now(),
        );
        let body = match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => body,
            Err(_) if status != 200 => return classify_http(status, delay, None),
            Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
                return branch(
                    "invalidResponse",
                    FailureKind::ResponseTooLarge,
                    "Meta response exceeded the configured limit",
                );
            }
            Err(_) => return retry(FailureKind::Transport, "Meta response was interrupted", 0.0),
        };
        let secret = token.reveal();
        if body
            .windows(secret.len())
            .any(|window| window == secret.as_bytes())
        {
            return credential_failure();
        }
        let document = serde_json::from_slice::<Value>(&body).ok();
        if document
            .as_ref()
            .is_some_and(|value| reflects_token(value, secret))
        {
            return credential_failure();
        }
        if status != 200 {
            let graph_error = (status >= 400)
                .then(|| document.as_ref().and_then(graph_retry_kind))
                .flatten();
            return classify_http(status, delay, graph_error);
        }
        match document.as_ref().and_then(project) {
            Some(output) => QueryAttempt::branch(success, output, Receipt::default(), None),
            None => branch(
                "invalidResponse",
                FailureKind::Protocol,
                "Meta returned invalid metadata",
            ),
        }
    }
}

fn ad_path(input: &GetAdInput) -> Option<String> {
    if !valid_id(&input.ad_id) {
        return None;
    }
    let query = page_query(AD_FIELDS, "", 0, "")?;
    Some(format!("/{}?{query}", input.ad_id))
}

fn collection_path(input: &ListMarketingObjectsInput, collection: &str) -> Option<String> {
    if !valid_id(&input.account_id) {
        return None;
    }
    let query = page_query(AD_FIELDS, "", input.limit, &input.after)?;
    Some(format!("/act_{}/{collection}?{query}", input.account_id))
}

fn insights_path(input: &GetInsightsInput) -> Option<String> {
    let id = input
        .object_id
        .strip_prefix("act_")
        .unwrap_or(&input.object_id);
    if !valid_id(id)
        || input.date_preset.len() > 40
        || !input
            .date_preset
            .bytes()
            .all(|byte| byte.is_ascii_lowercase() || byte.is_ascii_digit() || byte == b'_')
    {
        return None;
    }
    let query = page_query(
        INSIGHT_FIELDS,
        &input.date_preset,
        input.limit,
        &input.after,
    )?;
    Some(format!("/{}/insights?{query}", input.object_id))
}

fn page_query(fields: &str, date_preset: &str, limit: i64, after: &str) -> Option<String> {
    if !(0..=500).contains(&limit) || (!after.is_empty() && !valid_cursor(after)) {
        return None;
    }
    let mut query = form_urlencoded::Serializer::new(String::new());
    if !after.is_empty() {
        query.append_pair("after", after);
    }
    if !date_preset.is_empty() {
        query.append_pair("date_preset", date_preset);
    }
    query.append_pair("fields", fields);
    if limit != 0 {
        query.append_pair("limit", &limit.to_string());
    }
    Some(query.finish())
}

fn project_collection(document: &Value) -> Option<MarketingObjectsPage> {
    let objects = document
        .get("data")?
        .as_array()?
        .iter()
        .map(|row| {
            let id = row.get("id")?.as_str()?;
            if !valid_id(id) {
                return None;
            }
            ad_metadata(row, id)
        })
        .collect::<Option<Vec<_>>>()?;
    Some(MarketingObjectsPage {
        objects,
        next_cursor: page_cursor(document)?.into(),
    })
}

fn project_insights(document: &Value) -> Option<InsightsPage> {
    let rows = document
        .get("data")?
        .as_array()?
        .iter()
        .map(insight_metrics)
        .collect::<Option<Vec<_>>>()?;
    Some(InsightsPage {
        rows,
        next_cursor: page_cursor(document)?.into(),
    })
}

fn ad_metadata(document: &Value, requested_id: &str) -> Option<AdMetadata> {
    let id = document.get("id")?.as_str()?;
    let name = document.get("name")?.as_str()?;
    let status = document.get("status")?.as_str()?;
    let effective_status = document.get("effective_status")?.as_str()?;
    if id != requested_id || name.is_empty() || status.is_empty() || effective_status.is_empty() {
        return None;
    }
    Some(AdMetadata {
        id: id.into(),
        name: name.into(),
        status: status.into(),
        effective_status: effective_status.into(),
    })
}

fn insight_metrics(document: &Value) -> Option<InsightMetrics> {
    let account_id = text(document.get("account_id"))?;
    let date_start = text(document.get("date_start"))?;
    let date_stop = text(document.get("date_stop"))?;
    let impressions = text(document.get("impressions"))?;
    let clicks = text(document.get("clicks"))?;
    let spend = text(document.get("spend"))?;
    if account_id.is_empty()
        || !valid_date(date_start)
        || !valid_date(date_stop)
        || !digits(impressions)
        || !digits(clicks)
        || !spend.split_once('.').map_or_else(
            || digits(spend),
            |(whole, fraction)| digits(whole) && digits(fraction),
        )
    {
        return None;
    }
    Some(InsightMetrics {
        account_id: account_id.into(),
        campaign_id: text(document.get("campaign_id"))?.into(),
        ad_set_id: text(document.get("adset_id"))?.into(),
        ad_id: text(document.get("ad_id"))?.into(),
        date_start: date_start.into(),
        date_stop: date_stop.into(),
        impressions: impressions.into(),
        clicks: clicks.into(),
        spend: spend.into(),
    })
}

fn page_cursor(document: &Value) -> Option<&str> {
    let paging = optional_object(document.get("paging"))?;
    let cursors = optional_object(paging.and_then(|value| value.get("cursors")))?;
    let after = text(cursors.and_then(|value| value.get("after")))?;
    if text(paging.and_then(|value| value.get("next")))?.is_empty() {
        Some("")
    } else {
        valid_cursor(after).then_some(after)
    }
}

fn optional_object(value: Option<&Value>) -> Option<Option<&Value>> {
    match value {
        None | Some(Value::Null) => Some(None),
        Some(value @ Value::Object(_)) => Some(Some(value)),
        _ => None,
    }
}

fn text(value: Option<&Value>) -> Option<&str> {
    match value {
        None | Some(Value::Null) => Some(""),
        Some(value) => value.as_str(),
    }
}

fn valid_id(value: &str) -> bool {
    value.len() <= 40 && digits(value)
}

fn digits(value: &str) -> bool {
    !value.is_empty() && value.bytes().all(|byte| byte.is_ascii_digit())
}

fn valid_date(date: &str) -> bool {
    date.len() == 10
        && date.bytes().enumerate().all(|(index, byte)| match index {
            4 | 7 => byte == b'-',
            _ => byte.is_ascii_digit(),
        })
}

fn valid_cursor(cursor: &str) -> bool {
    (1..=1000).contains(&cursor.len())
        && cursor
            .bytes()
            .all(|byte| byte.is_ascii_alphanumeric() || b"_+=/-".contains(&byte))
}

fn reflects_token(document: &Value, token: &str) -> bool {
    match document {
        Value::String(value) => value.contains(token),
        Value::Array(items) => items.iter().any(|value| reflects_token(value, token)),
        Value::Object(fields) => fields.values().any(|value| reflects_token(value, token)),
        _ => false,
    }
}

fn graph_retry_kind(document: &Value) -> Option<FailureKind> {
    #[derive(Deserialize)]
    struct GraphError {
        code: Option<i64>,
        is_transient: Option<bool>,
    }
    let error: GraphError = serde_json::from_value(document.get("error")?.clone()).ok()?;
    if matches!(error.code, Some(4 | 17 | 32 | 341 | 613 | 80_000..=80_014)) {
        Some(FailureKind::RateLimit)
    } else {
        error
            .is_transient
            .unwrap_or(false)
            .then_some(FailureKind::Availability)
    }
}
