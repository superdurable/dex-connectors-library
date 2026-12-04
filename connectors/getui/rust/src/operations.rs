// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    Client, Credentials, generated_definitions,
    models::*,
    report_response::{self, DailyReportToken},
};
use chrono::{DateTime, FixedOffset, NaiveDate, Utc};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError,
    providerhttp::{self, ProviderHttpError, ProviderHttpRequest},
};
use sha2::{Digest, Sha256};
use std::{sync::Arc, time::SystemTime};
const ROOT: &str = "https://restapi.getui.com/v2";

/// Read one historical day of Getui delivery totals.
pub struct GetDailyPushReportOperation {
    client: Arc<Client>,
    clock: Arc<dyn Fn() -> SystemTime + Send + Sync>,
}
impl GetDailyPushReportOperation {
    /// Bind the report clock used for local date checks, signatures and token expiry.
    pub fn with_clock(
        client: Arc<Client>,
        clock: impl Fn() -> SystemTime + Send + Sync + 'static,
    ) -> Self {
        Self {
            client,
            clock: Arc::new(clock),
        }
    }
    fn report(
        &self,
        call: &Call<'_>,
        date: &str,
    ) -> Result<GetDailyPushReportOutput, ProviderOutcome> {
        let now = DateTime::<Utc>::from((self.clock)());
        let selected = NaiveDate::parse_from_str(date, "%Y-%m-%d").ok();
        if date.len() != 10
            || !date.as_bytes()[..4].iter().all(u8::is_ascii_digit)
            || !selected.is_some_and(|day| {
                day.format("%Y-%m-%d").to_string() == date
                    && day
                        < now
                            .with_timezone(&FixedOffset::east_opt(8 * 3600).unwrap())
                            .date_naive()
            })
        {
            return Err(ProviderOutcome::Branch("defect", FailureKind::Validation));
        }
        let credentials = self
            .client
            .credentials
            .resolve(call)
            .ok()
            .filter(|c| {
                !c.app_id.is_empty()
                    && c.app_id.len() <= 128
                    && c.app_id
                        .bytes()
                        .all(|b| b.is_ascii_alphanumeric() || matches!(b, b'-' | b'_'))
                    && valid_opaque(c.app_key.reveal())
                    && valid_opaque(c.master_secret.reveal())
            })
            .ok_or(ProviderOutcome::Branch(
                "defect",
                FailureKind::Authentication,
            ))?;
        let fingerprint = hash(&format!(
            "{}\0{}\0{}",
            credentials.app_id,
            credentials.app_key.reveal(),
            credentials.master_secret.reveal()
        ));
        let token = self.token_for(&credentials, &fingerprint)?;
        let request = ProviderHttpRequest::new(
            "GET",
            format!("{ROOT}/{}/report/push/date/{date}", credentials.app_id),
        )
        .header("Accept", "application/json")
        .header("Token", &token);
        let (code, totals) = report_response::report(&self.exchange(request)?, date)
            .ok_or(ProviderOutcome::Protocol)?;
        if code == 10001 {
            let mut tokens = self.client.tokens.lock().expect("Getui token cache");
            if tokens
                .get(&fingerprint)
                .is_some_and(|saved| saved.value == token)
            {
                tokens.remove(&fingerprint);
            }
            return Err(ProviderOutcome::Retry(FailureKind::Authentication, 0.0));
        }
        if code != 0 {
            return Err(ProviderOutcome::Branch(
                "providerRejected",
                FailureKind::ProviderRejection,
            ));
        }
        totals.ok_or(ProviderOutcome::Protocol)
    }
    fn token_for(&self, c: &Credentials, fingerprint: &str) -> Result<String, ProviderOutcome> {
        let mut tokens = self.client.tokens.lock().expect("Getui token cache");
        let now = || DateTime::<Utc>::from((self.clock)()).timestamp_millis();
        if let Some(token) = tokens.get(fingerprint)
            && token.valid_at(now())
        {
            return Ok(token.value.clone());
        }
        let timestamp = now().to_string();
        let sign = hash(&format!(
            "{}{timestamp}{}",
            c.app_key.reveal(),
            c.master_secret.reveal()
        ));
        let payload =
            serde_json::json!({"appkey":c.app_key.reveal(),"timestamp":timestamp,"sign":sign});
        let request = ProviderHttpRequest::new("POST", format!("{ROOT}/{}/auth", c.app_id))
            .header("Accept", "application/json")
            .header("Content-Type", "application/json;charset=utf-8")
            .body(payload.to_string().into_bytes());
        let (code, value, expiry) =
            report_response::auth(&self.exchange(request)?).ok_or(ProviderOutcome::Protocol)?;
        if code != 0 {
            return Err(ProviderOutcome::Branch(
                "providerRejected",
                FailureKind::Authentication,
            ));
        }
        let token = DailyReportToken {
            value,
            expires_at: expiry.parse().map_err(|_| ProviderOutcome::Protocol)?,
        };
        if !valid_opaque(&token.value) || !token.valid_at(now()) {
            return Err(ProviderOutcome::Protocol);
        }
        let result = token.value.clone();
        tokens.insert(fingerprint.to_owned(), token);
        Ok(result)
    }
    fn exchange(&self, request: ProviderHttpRequest) -> Result<Vec<u8>, ProviderOutcome> {
        let unavailable = || ProviderOutcome::Retry(FailureKind::Availability, 0.0);
        let mut response = self
            .client
            .http
            .send_traced(&request)
            .map_err(|_| unavailable())?;
        let status = response.status();
        if matches!(status, 408 | 429) || status >= 500 {
            return Err(ProviderOutcome::Retry(
                if status == 429 {
                    FailureKind::RateLimit
                } else {
                    FailureKind::Availability
                },
                providerhttp::parse_retry_after(
                    response.headers().get("Retry-After").unwrap_or(""),
                    SystemTime::now(),
                ),
            ));
        }
        if status != 200 {
            return Err(ProviderOutcome::Branch(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
            ));
        }
        providerhttp::read_bounded_body(&mut response, self.client.max_response_bytes).map_err(
            |e| match e {
                ProviderHttpError::BodyTooLarge(_) => {
                    ProviderOutcome::Branch("invalidResponse", FailureKind::ResponseTooLarge)
                }
                _ => unavailable(),
            },
        )
    }
}
enum ProviderOutcome {
    Protocol,
    Branch(&'static str, FailureKind),
    Retry(FailureKind, f64),
}
impl Query for GetDailyPushReportOperation {
    type Input = GetDailyPushReportInput;
    type Output = GetDailyPushReportOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetDailyPushReport::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.report(call, &input.date) {
            Ok(totals) => QueryAttempt::branch("found", totals, Receipt::default(), None),
            Err(ProviderOutcome::Protocol) => failed(
                "invalidResponse",
                FailureKind::Protocol,
                "Invalid Getui response",
            ),
            Err(ProviderOutcome::Branch(name, kind)) => {
                failed(name, kind, "Getui report request rejected")
            }
            Err(ProviderOutcome::Retry(kind, delay)) => {
                retry(kind, "Getui request requires retry", delay)
            }
        }
    }
}
fn valid_opaque(value: &str) -> bool {
    (1..=1024).contains(&value.len()) && value.bytes().all(|b| (33..=126).contains(&b))
}
fn hash(value: &str) -> String {
    hex::encode(Sha256::digest(value.as_bytes()))
}
/// Bind the daily report Query and its branches to the named Getui connection.
pub fn new_get_daily_push_report_step<I>(
    config: QueryStepConfig<I, GetDailyPushReportOperation>,
) -> Result<QueryStep<I, GetDailyPushReportOperation>, ValidationError> {
    if config.connection.provider != "getui" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
fn failed(
    branch: &str,
    kind: FailureKind,
    message: &str,
) -> QueryAttempt<GetDailyPushReportOutput> {
    QueryAttempt::branch(
        branch,
        GetDailyPushReportOutput::default(),
        Receipt::default(),
        Some(Failure::new(kind, "getui", "getDailyPushReport", message)),
    )
}
fn retry(kind: FailureKind, message: &str, delay: f64) -> QueryAttempt<GetDailyPushReportOutput> {
    QueryAttempt::retry(
        Failure::new(kind, "getui", "getDailyPushReport", message),
        delay,
    )
}
