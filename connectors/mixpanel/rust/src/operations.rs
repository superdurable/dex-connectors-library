// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{
    Client, generated_definitions,
    models::*,
    wire::{DispatchFailure, Fields},
};
use dex_connectors_sdk::{
    Call, CallId, Failure, FailureKind, IdempotencyKey, Mutation, MutationAttempt,
    MutationDefinition, MutationStep, MutationStepConfig, Query, QueryAttempt, QueryDefinition,
    QueryStep, QueryStepConfig, Receipt, ValidationError,
};
use serde_json::{json, value::RawValue};
use std::sync::Arc;

/// Provider operation for the Mixpanel TrackEvent Step.
pub struct TrackEventOperation(pub(crate) Arc<Client>);
impl Mutation for TrackEventOperation {
    type Input = TrackEventInput;
    type Output = EventImportResult;
    fn definition(&self) -> MutationDefinition {
        generated_definitions::TrackEvent::definition()
    }
    fn idempotency_key(&self, call_id: &CallId, _: &Self::Input) -> IdempotencyKey {
        let hash = ring::digest::digest(&ring::digest::SHA256, call_id.as_str().as_bytes());
        let mut key = String::with_capacity(36);
        use std::fmt::Write;
        for (i, byte) in hash.as_ref()[..16].iter().enumerate() {
            if matches!(i, 4 | 6 | 8 | 10) {
                key.push('-');
            }
            write!(key, "{byte:02x}").expect("writing to a String cannot fail");
        }
        IdempotencyKey::new(key)
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> MutationAttempt<Self::Output> {
        const OP: &str = "trackEvent";
        let defect = |message: &str| {
            MutationAttempt::branch(
                "defect",
                EventImportResult::default(),
                Receipt::default(),
                Some(Failure::new(
                    FailureKind::Validation,
                    "mixpanel",
                    OP,
                    message,
                )),
            )
        };
        if input.event.trim().is_empty()
            || input.distinct_id.trim().is_empty()
            || input.time <= 0
            || call.idempotency_key.as_str().len() != 36
        {
            return defect("event, distinctID, time, and stable call identity are required");
        }
        let mut props = serde_json::Map::new();
        for (key, value) in &input.properties {
            if key.trim().is_empty()
                || matches!(key.as_str(), "time" | "ip" | "$insert_id" | "distinct_id")
            {
                return defect("event properties include a reserved or blank name");
            }
            props.insert(key.clone(), json!(value));
        }
        props.insert("ip".into(), json!(0));
        props.insert("time".into(), json!(input.time));
        props.insert("distinct_id".into(), json!(input.distinct_id));
        props.insert("$insert_id".into(), json!(call.idempotency_key.as_str()));
        let body = json!([{"event":input.event,"properties":props}])
            .to_string()
            .replace('<', r"\u003c")
            .replace('>', r"\u003e")
            .replace('&', r"\u0026")
            .replace(' ', r"\u2028")
            .replace(' ', r"\u2029")
            .into_bytes();
        if body.len() >= 1 << 20 {
            return defect("event payload is invalid or too large");
        }
        let cfg = &self.0.config;
        match self.0.send(
            call,
            "POST",
            format!(
                "{}/import?project_id={}&strict=1",
                cfg.base_url, cfg.project_id
            ),
            Some((body, "application/json")),
        ) {
            Ok(body) => {
                let text = String::from_utf8_lossy(&body);
                let confirmed = serde_json::from_str::<Fields<'_>>(&text).and_then(|fields| {
                    Ok(fields.integer("code")? == 200
                        && fields.integer("num_records_imported")? == 1
                        && fields.text("status")? == "OK")
                });
                if matches!(confirmed, Ok(true)) {
                    MutationAttempt::branch(
                        "imported",
                        EventImportResult { imported: true },
                        Receipt::default(),
                        None,
                    )
                } else {
                    MutationAttempt::retry(
                        Failure::new(
                            FailureKind::Protocol,
                            "mixpanel",
                            OP,
                            "Mixpanel returned an unusable import confirmation",
                        ),
                        0.0,
                    )
                }
            }
            Err(error) => match error.status {
                Some(400 | 401 | 403 | 404 | 411 | 413 | 414 | 415 | 422) => {
                    MutationAttempt::branch(
                        "providerRejected",
                        EventImportResult::default(),
                        Receipt::default(),
                        Some(error.failure(OP)),
                    )
                }
                Some(status) => MutationAttempt::retry(
                    Failure::new(
                        FailureKind::Availability,
                        "mixpanel",
                        OP,
                        format!(
                            "Mixpanel answered event import with HTTP {status}, so its outcome is unknown"
                        ),
                    ),
                    0.0,
                ),
                None if error.kind == FailureKind::Authentication => MutationAttempt::branch(
                    "defect",
                    EventImportResult::default(),
                    Receipt::default(),
                    Some(error.failure(OP)),
                ),
                None => MutationAttempt::retry(error.failure(OP), error.delay),
            },
        }
    }
}
/// Bind TrackEvent to a named Mixpanel connection with its manifest retry defaults.
pub fn new_track_event_step<I>(
    config: MutationStepConfig<I, TrackEventOperation>,
) -> Result<MutationStep<I, TrackEventOperation>, ValidationError> {
    if config.connection.provider != "mixpanel" {
        return Err(ValidationError::new("connection provider differs"));
    }
    MutationStep::new(config)
}
/// Provider operation for the Mixpanel ExportEvents Step.
pub struct ExportEventsOperation(pub(crate) Arc<Client>);
impl Query for ExportEventsOperation {
    type Input = ExportEventsInput;
    type Output = ExportedEvents;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ExportEvents::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok(value) => QueryAttempt::branch("exported", value, Receipt::default(), None),
            Err(error) => error.query("exportEvents"),
        }
    }
}
impl ExportEventsOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &ExportEventsInput,
    ) -> Result<ExportedEvents, DispatchFailure> {
        let cfg = &self.0.config;
        let date = |s: &str| {
            if s.len() == 10 && s.as_bytes()[4] == b'-' && s.as_bytes()[7] == b'-' {
                chrono::NaiveDate::parse_from_str(s, "%Y-%m-%d").ok()
            } else {
                None
            }
        };
        let days = date(&input.from_date)
            .zip(date(&input.to_date))
            .map(|(a, b)| (b - a).num_days());
        if !matches!(days, Some(0..=30)) || !(1..=100).contains(&input.limit) {
            return Err(DispatchFailure::new(
                FailureKind::Validation,
                "date range and limit must be valid",
            ));
        }
        let url = format!(
            "{}/export?from_date={}&limit={}&project_id={}&to_date={}",
            cfg.export_base_url, input.from_date, input.limit, cfg.project_id, input.to_date
        );
        let body = self.0.send(call, "GET", url, None)?;
        let invalid = |_: serde_json::Error| {
            DispatchFailure::new(FailureKind::Protocol, "Mixpanel returned invalid JSONL")
        };
        let mut result = ExportedEvents::default();
        for line in String::from_utf8_lossy(&body)
            .split('\n')
            .filter(|s| !s.trim().is_empty())
        {
            let fields: Fields<'_> = serde_json::from_str(line).map_err(invalid)?;
            let event = fields.text("event").map_err(invalid)?;
            if event.is_empty() {
                return Err(DispatchFailure::new(
                    FailureKind::Protocol,
                    "Mixpanel returned invalid JSONL",
                ));
            }
            let props: Fields<'_> =
                serde_json::from_str(fields.raw("properties")).map_err(invalid)?;
            result.events.push(ExportedEvent {
                event,
                time: props.integer("time").map_err(invalid)?,
                distinct_id: props.text("distinct_id").map_err(invalid)?,
                insert_id: props.text("$insert_id").map_err(invalid)?,
            });
            if result.events.len() > input.limit as usize {
                return Err(DispatchFailure::new(
                    FailureKind::Protocol,
                    "Mixpanel returned more events than requested",
                ));
            }
        }
        Ok(result)
    }
}
/// Bind ExportEvents to a named Mixpanel connection with its manifest retry defaults.
pub fn new_export_events_step<I>(
    config: QueryStepConfig<I, ExportEventsOperation>,
) -> Result<QueryStep<I, ExportEventsOperation>, ValidationError> {
    if config.connection.provider != "mixpanel" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
/// Provider operation for the Mixpanel QueryProfiles Step.
pub struct QueryProfilesOperation(pub(crate) Arc<Client>);
impl Query for QueryProfilesOperation {
    type Input = QueryProfilesInput;
    type Output = QueriedProfiles;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::QueryProfiles::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok(value) => QueryAttempt::branch("queried", value, Receipt::default(), None),
            Err(error) => error.query("queryProfiles"),
        }
    }
}
impl QueryProfilesOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &QueryProfilesInput,
    ) -> Result<QueriedProfiles, DispatchFailure> {
        let cfg = &self.0.config;
        if input.distinct_id.trim().is_empty() {
            return Err(DispatchFailure::new(
                FailureKind::Validation,
                "distinctID is required",
            ));
        }
        let form = form_urlencoded::Serializer::new(String::new())
            .append_pair("distinct_id", &input.distinct_id)
            .finish()
            .replace('*', "%2A")
            .replace("%7E", "~");
        let body = self.0.send(
            call,
            "POST",
            format!(
                "{}/engage?project_id={}",
                cfg.query_base_url, cfg.project_id
            ),
            Some((form.into_bytes(), "application/x-www-form-urlencoded")),
        )?;
        let text = String::from_utf8_lossy(&body);
        let invalid = || {
            DispatchFailure::new(
                FailureKind::Protocol,
                "Mixpanel returned an invalid profile query response",
            )
        };
        let page = serde_json::from_str::<Fields<'_>>(&text).map_err(|_| invalid())?;
        let rows: Vec<Fields<'_>> =
            serde_json::from_str(page.raw("results")).map_err(|_| invalid())?;
        if page.text("status").map_err(|_| invalid())? != "ok" || rows.len() > 1 {
            return Err(invalid());
        }
        let Some(row) = rows.first() else {
            return Ok(QueriedProfiles::default());
        };
        let token = row.raw("$distinct_id");
        let id = if token.starts_with('"') {
            row.text("$distinct_id").map_err(|_| invalid())?
        } else if token.starts_with('-') || token.as_bytes()[0].is_ascii_digit() {
            token.to_owned()
        } else {
            String::new()
        };
        if id.is_empty() {
            return Err(DispatchFailure::new(
                FailureKind::Protocol,
                "Mixpanel returned an invalid profile identity",
            ));
        }
        Ok(QueriedProfiles {
            distinct_ids: vec![id],
        })
    }
}
/// Bind QueryProfiles to a named Mixpanel connection with its manifest retry defaults.
pub fn new_query_profiles_step<I>(
    config: QueryStepConfig<I, QueryProfilesOperation>,
) -> Result<QueryStep<I, QueryProfilesOperation>, ValidationError> {
    if config.connection.provider != "mixpanel" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
/// Provider operation for the Mixpanel ListSavedCohorts Step.
pub struct ListSavedCohortsOperation(pub(crate) Arc<Client>);
impl Query for ListSavedCohortsOperation {
    type Input = ListSavedCohortsInput;
    type Output = SavedCohorts;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListSavedCohorts::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read(call, input) {
            Ok(value) => QueryAttempt::branch("listed", value, Receipt::default(), None),
            Err(error) => error.query("listSavedCohorts"),
        }
    }
}
impl ListSavedCohortsOperation {
    fn read(
        &self,
        call: &Call<'_>,
        input: &ListSavedCohortsInput,
    ) -> Result<SavedCohorts, DispatchFailure> {
        let cfg = &self.0.config;
        if !(1..=1000).contains(&input.limit) {
            return Err(DispatchFailure::new(
                FailureKind::Validation,
                "limit must be from 1 through 1000",
            ));
        }
        let body = self.0.send(
            call,
            "POST",
            format!(
                "{}/cohorts/list?project_id={}",
                cfg.query_base_url, cfg.project_id
            ),
            None,
        )?;
        let text = String::from_utf8_lossy(&body);
        let invalid = |_: serde_json::Error| {
            DispatchFailure::new(
                FailureKind::Protocol,
                "Mixpanel returned invalid saved cohorts",
            )
        };
        let rows: Vec<&RawValue> = serde_json::from_str(&text).map_err(invalid)?;
        let mut result = SavedCohorts::default();
        let mut invalid_metadata = false;
        for row in rows {
            let fields: Fields<'_> = serde_json::from_str(row.get()).map_err(invalid)?;
            let cohort = SavedCohort {
                id: fields.integer("id").map_err(invalid)?,
                name: fields.text("name").map_err(invalid)?,
                count: fields.integer("count").map_err(invalid)?,
            };
            invalid_metadata |= cohort.id <= 0 || cohort.name.is_empty() || cohort.count < 0;
            if result.cohorts.len() < input.limit as usize {
                result.cohorts.push(cohort);
            }
        }
        if invalid_metadata {
            return Err(DispatchFailure::new(
                FailureKind::Protocol,
                "Mixpanel returned invalid cohort metadata",
            ));
        }
        Ok(result)
    }
}
/// Bind ListSavedCohorts to a named Mixpanel connection with its manifest retry defaults.
pub fn new_list_saved_cohorts_step<I>(
    config: QueryStepConfig<I, ListSavedCohortsOperation>,
) -> Result<QueryStep<I, ListSavedCohortsOperation>, ValidationError> {
    if config.connection.provider != "mixpanel" {
        return Err(ValidationError::new("connection provider differs"));
    }
    QueryStep::new(config)
}
