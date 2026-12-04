// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{Client, UpsertRecordInput, UpsertRecordOperation};
use dex_connectors_sdk::dex_sdk::{
    Context, Flow, HandlerResult, Step, StepDecision, StepList, StepOptions,
};
use dex_connectors_sdk::{
    ConnectionRef, Mutation, StepAttempt, dex_retry_error, run_step_mutation,
};
use serde::{Deserialize, Serialize};
use std::{error::Error, sync::Arc};

const CONNECTION_NAME: &str = "zoho-crm-sales";

#[derive(Clone, Deserialize, Serialize)]
#[serde(rename_all = "camelCase")]
struct UpsertRecordRequest {
    module: String,
    email: String,
    last_name: String,
    triggers: Option<Vec<String>>,
    should_skip_automation: Option<bool>,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Create or update a contact using its email as the duplicate-check field."
struct WriteRecord {
    operation: UpsertRecordOperation,
}

impl Step for WriteRecord {
    type Input = UpsertRecordRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("zoho", CONNECTION_NAME),
            &UpsertRecordInput {
                module: input.module,
                duplicate_check_fields: vec!["Email".into()],
                fields: std::collections::BTreeMap::from([
                    ("Email".into(), input.email.into()),
                    ("Last_Name".into(), input.last_name.into()),
                ]),
                triggers: input.triggers.unwrap_or_default(),
                should_skip_automation: input.should_skip_automation.unwrap_or_default(),
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "upserted" {
            return Ok(StepDecision::force_fail(format!(
                "Zoho CRM write selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpsertRecordFlow {
    write: WriteRecord,
}

impl Flow for UpsertRecordFlow {
    type StartInput = UpsertRecordRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmUpsertRecord"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpsertRecordFlow {
        write: WriteRecord {
            operation: client.upsert_record(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::UpsertRecordOutput;
    let fixture = support::fixture::RecordedProviderServer::start("upsertRecord")?;
    let client = fixture.client()?;
    let result: UpsertRecordOutput = support::run_flow_once(
        || {
            Ok(UpsertRecordFlow {
                write: WriteRecord {
                    operation: client.upsert_record(),
                },
            })
        },
        UpsertRecordRequest {
            module: fixture.input["module"].as_str().unwrap().into(),
            email: fixture.input["fields"]["Email"].as_str().unwrap().into(),
            last_name: fixture.input["fields"]["Last_Name"]
                .as_str()
                .unwrap()
                .into(),
            triggers: serde_json::from_value(fixture.input["triggers"].clone())?,
            should_skip_automation: None,
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
