// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_kingsoftoffice::{
    Client, ListFolderFilesInput, ListFolderFilesOperation, ListFolderFilesOutput,
    new_list_folder_files_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "kingsoftoffice";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct ListFolderFilesRequest {
    #[serde(default)]
    drive_id: String,
    parent_id: String,
    #[serde(default)]
    page_token: String,
}

// dex:group group-id:folder-files group-label:"ListFolderFiles"
// dex:explanation text:"Complete the Flow with the selected Wps result."
struct CompleteListFolderFiles;

impl Step for CompleteListFolderFiles {
    type Input = QueryResult<Option<ListFolderFilesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:kingsoftoffice group-label:"Wps"
// dex:explanation text:"Map the caller's selection to the Wps query."
struct PrepareListFolderFiles {
    query: Arc<QueryStep<ListFolderFilesInput, ListFolderFilesOperation>>,
}
impl Step for PrepareListFolderFiles {
    type Input = ListFolderFilesRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ListFolderFilesInput {
            drive_id: input.drive_id,
            parent_id: input.parent_id,
            page_token: input.page_token,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListFolderFilesInput, ListFolderFilesOperation>,
        >(&self.query, filters))
    }
}

struct ListFolderFilesFlow {
    start: PrepareListFolderFiles,
    query: Arc<QueryStep<ListFolderFilesInput, ListFolderFilesOperation>>,
    complete: CompleteListFolderFiles,
}

impl ListFolderFilesFlow {
    fn new(operation: ListFolderFilesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListFolderFiles;
        let config = QueryStepConfig::new(
            "ListFolderFiles",
            StepAnnotations::new(
                "folder-files",
                "ListFolderFiles",
                "List one page of WPS folder contents.",
            ),
            operation,
            ConnectionRef::new("kingsoftoffice", CONNECTION_NAME),
            |input: &ListFolderFilesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_folder_files_step(config)?);
        Ok(Self {
            start: PrepareListFolderFiles {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListFolderFilesFlow {
    type StartInput = ListFolderFilesRequest;

    fn flow_type(&self) -> &'static str {
        "RustWpsListFolderFiles"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListFolderFilesInput, ListFolderFilesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListFolderFilesFlow::new(client.list_folder_files())?)
}
#[test]
fn retries_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = Arc::new(support::fixture::RecordedProvider::new(
        "listFolderFiles-success",
    ));
    let (client, connections) = fixture.client()?;
    for run in 1..=2 {
        let result: ListFolderFilesOutput = support::read_once(
            || ListFolderFilesFlow::new(client.list_folder_files()),
            serde_json::from_value(fixture.scenario["input"].clone())?,
        )?;
        assert_eq!(
            serde_json::to_value(result)?,
            fixture.scenario["expected"]["output"]
        );
        assert_eq!(
            fixture.calls.load(std::sync::atomic::Ordering::SeqCst),
            2 * run + 1
        );
        if run == 1 {
            use dex_connectors_sdk::projectconfig::{ConnectionKey, CredentialMaterial};
            connections.replace_credential(
                &ConnectionKey::new("kingsoftoffice", "kingsoftoffice"),
                1,
                &CredentialMaterial {
                    credentials: serde_json::from_value(
                        serde_json::json!({"app_id":"AK123456","app_key":"rotated-key"}),
                    )?,
                    expires_at: None,
                    auth_method: "api_key".into(),
                },
            )?;
        }
    }
    Ok(())
}
