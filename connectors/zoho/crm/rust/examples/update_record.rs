// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_zoho_crm::{Client, UpdateRecordInput, UpdateRecordOperation};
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
struct UpdateRecordRequest {
    module: String,
    record_id: String,
    stage: String,
    triggers: Option<Vec<String>>,
    should_skip_automation: Option<bool>,
}

// dex:group group-id:zoho-crm group-label:"Zoho CRM"
// dex:explanation text:"Set the stage of a Zoho CRM deal."
struct WriteRecord {
    operation: UpdateRecordOperation,
}

impl Step for WriteRecord {
    type Input = UpdateRecordRequest;

    fn options(&self) -> StepOptions<Self::Input> {
        support::step_options(self.operation.definition().step_defaults)
    }

    fn execute(&self, context: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let attempt = StepAttempt::new(context);
        let result = run_step_mutation(
            &self.operation,
            &attempt,
            ConnectionRef::new("zoho", CONNECTION_NAME),
            &UpdateRecordInput {
                module: input.module,
                record_id: input.record_id,
                fields: std::collections::BTreeMap::from([("Stage".into(), input.stage.into())]),
                triggers: input.triggers.unwrap_or_default(),
                should_skip_automation: input.should_skip_automation.unwrap_or_default(),
            },
            None,
        )
        .into_result()
        .map_err(|failure| dex_retry_error(&failure))?;
        if result.branch != "updated" {
            return Ok(StepDecision::force_fail(format!(
                "Zoho CRM write selected {}",
                result.branch
            )));
        }
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct UpdateRecordFlow {
    write: WriteRecord,
}

impl Flow for UpdateRecordFlow {
    type StartInput = UpdateRecordRequest;

    fn flow_type(&self) -> &'static str {
        "RustZohoCrmUpdateRecord"
    }

    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.write)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(UpdateRecordFlow {
        write: WriteRecord {
            operation: client.update_record(),
        },
    })
}

#[test]
#[ignore = "requires a running Dex server"]
fn retries_a_provider_503_in_dex() -> Result<(), Box<dyn Error>> {
    use dex_connector_zoho_crm::UpdateRecordOutput;
    let fixture = support::fixture::RecordedProviderServer::start("updateRecord")?;
    let client = fixture.client()?;
    let result: UpdateRecordOutput = support::run_flow_once(
        || {
            Ok(UpdateRecordFlow {
                write: WriteRecord {
                    operation: client.update_record(),
                },
            })
        },
        UpdateRecordRequest {
            module: fixture.input["module"].as_str().unwrap().into(),
            record_id: fixture.input["recordId"].as_str().unwrap().into(),
            stage: fixture.input["fields"]["Stage"].as_str().unwrap().into(),
            triggers: serde_json::from_value(fixture.input["triggers"].clone())?,
            should_skip_automation: None,
        },
    )?;
    assert_eq!(serde_json::to_value(result)?, fixture.expected);
    fixture.verify();
    Ok(())
}
