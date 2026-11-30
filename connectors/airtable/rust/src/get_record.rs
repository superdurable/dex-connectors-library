// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, generated_definitions, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Serialize};
use serde_json::value::RawValue;
use std::{collections::BTreeMap, sync::Arc};

/// Identifies one Airtable record in a base and table.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetRecordInput {
    /// Stable base ID beginning with app.
    pub base_id: String,
    /// Table ID or literal table name.
    pub table_id_or_name: String,
    /// Stable record ID beginning with rec.
    pub record_id: String,
}

/// An Airtable record with its UTC creation time and exact JSON cell values.
#[derive(Clone, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Record {
    /// Stable provider record ID.
    pub id: String,
    /// Instant the record was created, in UTC with nanosecond precision.
    pub created_time: Rfc3339NanoTimestamp,
    /// Fields keyed by provider names or IDs. JSON numbers retain their wire precision.
    pub fields: BTreeMap<String, Box<RawValue>>,
}

/// Query one record. Airtable may find a record elsewhere in the same base.
pub struct GetRecordOperation(pub(crate) Arc<Client>);
impl Query for GetRecordOperation {
    type Input = GetRecordInput;
    type Output = Record;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetRecord::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetRecordInput) -> QueryAttempt<Record> {
        let receipt = Receipt {
            provider_object_id: input.record_id.clone(),
            ..Receipt::default()
        };
        match self.0.exchange_record(call, "GET", input) {
            Ok(body) => match decode_record(&body, &input.record_id) {
                Some(record) => QueryAttempt::branch("found", record, receipt, None),
                None => QueryAttempt::branch(
                    "invalidResponse",
                    Record::default(),
                    receipt,
                    Some(Failure::new(
                        FailureKind::Protocol,
                        "airtable",
                        "getRecord",
                        "Invalid Airtable record response",
                    )),
                ),
            },
            Err(outcome) => {
                let failure = Failure::new(outcome.kind, "airtable", "getRecord", outcome.message);
                if outcome.branch.is_empty() {
                    QueryAttempt::retry(failure, outcome.delay)
                } else {
                    QueryAttempt::branch(
                        outcome.branch,
                        Record::default(),
                        outcome.receipt,
                        Some(failure),
                    )
                }
            }
        }
    }
}
/// Bind the getRecord Query and its typed branch targets to a Dex Step.
pub fn new_get_record_step<I>(
    config: QueryStepConfig<I, GetRecordOperation>,
) -> Result<QueryStep<I, GetRecordOperation>, ValidationError> {
    if config.connection.provider != "airtable" {
        return Err(ValidationError::new("Airtable provider differs"));
    }
    QueryStep::new(config)
}
fn decode_record(body: &[u8], expected_id: &str) -> Option<Record> {
    let wire: ProviderFields = serde_json::from_slice(body).ok()?;
    decode_provider_record(wire).filter(|record| record.id == expected_id)
}
pub(crate) fn decode_provider_record(wire: ProviderFields) -> Option<Record> {
    let id: String = wire.value("id")?;
    if !crate::record_exchange::valid_id(&id, "rec") {
        return None;
    }
    let timestamp: Rfc3339NanoTimestamp = wire.value("createdtime")?;
    let fields = match wire.0.get("fields") {
        None => BTreeMap::new(),
        Some(raw) => serde_json::from_str::<Option<BTreeMap<String, Box<RawValue>>>>(raw.get())
            .ok()?
            .unwrap_or_default(),
    };
    Some(Record {
        id,
        created_time: timestamp.to_utc(),
        fields,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn preserves_literal_table_names_and_nanosecond_records() {
        assert_eq!(
            crate::record_exchange::escape_segment("Case / 人+?"),
            "Case%20%2F%20%E4%BA%BA+%3F"
        );
        let wire=br#"{"ID":"recPolicyStandard","createdTIME":"2026-11-01T12:15:12.123456789+05:30","fields":{"Amount":1.0000000000000000001}}"#;
        let record = decode_record(wire, "recPolicyStandard").unwrap();
        assert_eq!(
            record.created_time.as_wire_str(),
            "2026-11-01T06:45:12.123456789Z"
        );
        assert_eq!(record.fields["Amount"].get(), "1.0000000000000000001");
        assert!(decode_record(wire, "recOtherRecord123").is_none());
    }
}
