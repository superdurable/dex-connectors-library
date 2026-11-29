// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use chrono::{DateTime, FixedOffset, NaiveDate, Timelike, Utc};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp::ProviderHttpRequest,
};
use std::sync::Arc;

pub(super) struct ReadFailure {
    branch: Option<&'static str>,
    kind: FailureKind,
    delay: f64,
}
impl ReadFailure {
    fn terminal(branch: &'static str, kind: FailureKind) -> Self {
        Self {
            branch: Some(branch),
            kind,
            delay: 0.0,
        }
    }
    fn retry(kind: FailureKind, delay: f64) -> Self {
        Self {
            branch: None,
            kind,
            delay,
        }
    }
    pub(super) fn availability() -> Self {
        Self::retry(FailureKind::Availability, 0.0)
    }
    pub(super) fn protocol() -> Self {
        Self::terminal("invalidResponse", FailureKind::Protocol)
    }
    pub(super) fn too_large() -> Self {
        Self::terminal("invalidResponse", FailureKind::ResponseTooLarge)
    }
    pub(super) fn http(status: u16, delay: f64) -> Self {
        match status {
            429 => Self::retry(FailureKind::RateLimit, delay),
            408 | 500.. => Self::retry(FailureKind::Availability, delay),
            _ => Self::terminal(
                "providerRejected",
                match status {
                    401 => FailureKind::Authentication,
                    403 => FailureKind::Authorization,
                    _ => FailureKind::ProviderRejection,
                },
            ),
        }
    }
    fn attempt(self) -> QueryAttempt<GetBehaviorSummaryOutput> {
        let error = Failure::new(
            self.kind,
            "douyin",
            "getBehaviorSummary",
            "Douyin behavior query failed",
        );
        match self.branch {
            None => QueryAttempt::retry(error, self.delay),
            Some(branch) => QueryAttempt::branch(
                branch,
                GetBehaviorSummaryOutput::default(),
                Receipt::default(),
                Some(error),
            ),
        }
    }
}
impl ProviderFields {
    fn optional<T: serde::de::DeserializeOwned>(
        &self,
        name: &str,
    ) -> Result<Option<T>, ReadFailure> {
        self.0
            .get(name)
            .map(|raw| serde_json::from_str::<Option<T>>(raw.get()))
            .transpose()
            .map(Option::flatten)
            .map_err(|_| ReadFailure::protocol())
    }
}
pub(super) fn decode_token(root: &ProviderFields) -> Result<(String, u64), ReadFailure> {
    let data = root.optional::<ProviderFields>("data")?.unwrap_or_default();
    let code = data
        .optional::<i64>("error_code")?
        .ok_or_else(ReadFailure::protocol)?;
    let lifetime = data.optional::<i64>("expires_in")?;
    let token = data.optional::<String>("access_token")?;
    match code {
        10020 => return Err(ReadFailure::retry(FailureKind::RateLimit, 0.0)),
        0 => {}
        _ => {
            return Err(ReadFailure::terminal(
                "providerRejected",
                FailureKind::Authentication,
            ));
        }
    }
    let token = token
        .filter(|s| !s.is_empty() && s.len() <= 1024 && s.bytes().all(|b| (33..=126).contains(&b)))
        .ok_or_else(ReadFailure::protocol)?;
    let lifetime = lifetime
        .filter(|l| (61..=86400).contains(l))
        .ok_or_else(ReadFailure::protocol)?;
    Ok((token, lifetime as u64))
}
/// Read one completed reporting day for the mini app.
pub struct GetBehaviorSummaryOperation(pub(crate) Arc<Client>);
impl Query for GetBehaviorSummaryOperation {
    type Input = GetBehaviorSummaryInput;
    type Output = GetBehaviorSummaryOutput;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetBehaviorSummary::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok(output) => QueryAttempt::branch("found", output, Receipt::default(), None),
            Err(failure) => failure.attempt(),
        }
    }
}
impl GetBehaviorSummaryOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &GetBehaviorSummaryInput,
    ) -> Result<GetBehaviorSummaryOutput, ReadFailure> {
        let zone = FixedOffset::east_opt(8 * 3600).unwrap();
        let now = DateTime::<Utc>::from((self.0.clock)()).with_timezone(&zone);
        let invalid_date = || ReadFailure::terminal("defect", FailureKind::Validation);
        let date =
            NaiveDate::parse_from_str(&input.date, "%Y-%m-%d").map_err(|_| invalid_date())?;
        let days = (now.date_naive() - date).num_days();
        if date.format("%Y-%m-%d").to_string() != input.date
            || !(if now.hour() < 10 { 2 } else { 1 }..=90).contains(&days)
        {
            return Err(invalid_date());
        }
        let start = date
            .and_hms_opt(0, 0, 0)
            .unwrap()
            .and_local_timezone(zone)
            .unwrap()
            .timestamp();
        let account = self
            .0
            .account(call)
            .map_err(|kind| ReadFailure::terminal("defect", kind))?;
        let token = self.0.token_for(&account)?;
        let request=ProviderHttpRequest::new("GET",format!("https://open.douyin.com/api/platform/v2/data_analysis/query_behavior_data/?end_time={}&start_time={start}",start+86399)).header("Access-Token",&token).header("Accept","application/json");
        let root = self.0.exchange(request)?;
        let code = root
            .optional::<i64>("err_no")?
            .ok_or_else(ReadFailure::protocol)?;
        let data = root.optional::<ProviderFields>("data")?.unwrap_or_default();
        let sum = data.optional::<ProviderFields>("sum")?.unwrap_or_default();
        let names = [
            "active_user_num",
            "new_user_num",
            "total_user_num",
            "open_time",
            "share_time",
        ];
        let mut counts = [None; 5];
        for (index, name) in names.into_iter().enumerate() {
            counts[index] = sum.optional::<i64>(name)?;
        }
        match code {
            -1 => return Err(ReadFailure::availability()),
            28001008 => {
                self.0.forget_token(&account, &token);
                return Err(ReadFailure::retry(FailureKind::Authentication, 0.0));
            }
            0 => {}
            _ => {
                return Err(ReadFailure::terminal(
                    "providerRejected",
                    FailureKind::ProviderRejection,
                ));
            }
        }
        let [
            Some(active_user_count),
            Some(new_user_count),
            Some(total_user_count),
            Some(open_count),
            Some(share_count),
        ] = counts.map(|n| n.filter(|value| *value >= 0))
        else {
            return Err(ReadFailure::protocol());
        };
        Ok(GetBehaviorSummaryOutput {
            active_user_count,
            new_user_count,
            total_user_count,
            open_count,
            share_count,
        })
    }
}
/// Bind getBehaviorSummary to its Douyin connection and branch targets.
pub fn new_get_behavior_summary_step<Input>(
    config: QueryStepConfig<Input, GetBehaviorSummaryOperation>,
) -> Result<QueryStep<Input, GetBehaviorSummaryOperation>, ValidationError> {
    if config.connection.provider != "douyin" {
        return Err(ValidationError::new("Douyin provider differs"));
    }
    QueryStep::new(config)
}
