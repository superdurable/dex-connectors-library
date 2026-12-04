// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_tiankechat::{
    Client, ListKnowledgeEntriesInput, ListKnowledgeEntriesOperation, ListKnowledgeEntriesOutput,
    new_list_knowledge_entries_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "tiankechat";

/// Start input for the application bound to the connection.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct KnowledgePageRequest {
    #[serde(default)]
    page: i64,
    #[serde(default)]
    limit: i64,
}

// dex:group group-id:tiankechat group-label:"TiankeChat"
// dex:explanation text:"Complete the Flow with the selected TiankeChat result."
struct CompleteListKnowledgeEntries;

impl Step for CompleteListKnowledgeEntries {
    type Input = QueryResult<Option<ListKnowledgeEntriesOutput>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:tiankechat group-label:"TiankeChat"
// dex:explanation text:"Request metadata for the connected TiankeChat application."
struct PrepareListKnowledgeEntries {
    query: Arc<QueryStep<ListKnowledgeEntriesInput, ListKnowledgeEntriesOperation>>,
}
impl Step for PrepareListKnowledgeEntries {
    type Input = KnowledgePageRequest;
    fn execute(&self, _: &mut Context, page: Self::Input) -> HandlerResult<StepDecision> {
        let input = ListKnowledgeEntriesInput {
            page: page.page,
            limit: page.limit,
        };
        Ok(StepDecision::go_to::<
            QueryStep<ListKnowledgeEntriesInput, ListKnowledgeEntriesOperation>,
        >(&self.query, input))
    }
}

struct ListKnowledgeEntriesFlow {
    start: PrepareListKnowledgeEntries,
    query: Arc<QueryStep<ListKnowledgeEntriesInput, ListKnowledgeEntriesOperation>>,
    complete: CompleteListKnowledgeEntries,
}

impl ListKnowledgeEntriesFlow {
    fn new(operation: ListKnowledgeEntriesOperation) -> Result<Self, ValidationError> {
        let complete = CompleteListKnowledgeEntries;
        let config = QueryStepConfig::new(
            "ListKnowledgeEntries",
            StepAnnotations::new(
                "tiankechat",
                "ListKnowledgeEntries",
                "Read the knowledge entry metadata.",
            ),
            operation,
            ConnectionRef::new("tiankechat", CONNECTION_NAME),
            |input: &ListKnowledgeEntriesInput| input.clone(),
            BTreeMap::from([("listed".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_list_knowledge_entries_step(config)?);
        Ok(Self {
            start: PrepareListKnowledgeEntries {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ListKnowledgeEntriesFlow {
    type StartInput = KnowledgePageRequest;

    fn flow_type(&self) -> &'static str {
        "RustTiankeChatListKnowledgeEntries"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ListKnowledgeEntriesInput, ListKnowledgeEntriesOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ListKnowledgeEntriesFlow::new(
        client.list_knowledge_entries(),
    )?)
}

#[test]
fn retries_and_returns_list_knowledge_entries() -> Result<(), Box<dyn Error>> {
    let provider = Arc::new(support::fixture::RecordedProvider::new());
    let client = provider.client()?;
    let result: ListKnowledgeEntriesOutput = support::read_once(
        || ListKnowledgeEntriesFlow::new(client.list_knowledge_entries()),
        serde_json::from_value(provider.scenario["input"].clone())?,
    )?;
    assert_eq!(
        serde_json::to_value(result)?,
        provider.scenario["expected"]["output"]
    );
    assert_eq!(provider.calls.load(std::sync::atomic::Ordering::SeqCst), 2);
    Ok(())
}
