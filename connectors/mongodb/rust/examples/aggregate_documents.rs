// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_mongodb::{
    AggregateDocumentsInput, AggregateDocumentsOperation, Client, DocumentSet,
    new_aggregate_documents_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "mongodb";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
struct StatusRequest {
    collection: String,
    status: String,
}

// dex:group group-id:aggregate-documents group-label:"AggregateDocuments"
// dex:explanation text:"Complete the Flow with the selected MongoDB result."
struct CompleteAggregateDocuments;

impl Step for CompleteAggregateDocuments {
    type Input = QueryResult<Option<DocumentSet>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:mongodb group-label:"MongoDB"
// dex:explanation text:"Map the caller's selection to the MongoDB query."
struct PrepareAggregateDocuments {
    query: Arc<QueryStep<AggregateDocumentsInput, AggregateDocumentsOperation>>,
}
impl Step for PrepareAggregateDocuments {
    type Input = StatusRequest;
    fn execute(&self, _: &mut Context, request: Self::Input) -> HandlerResult<StepDecision> {
        let filters = AggregateDocumentsInput {
            collection: request.collection,
            pipeline: Some(vec![
                serde_json::json!({"$match":{"status":request.status}}),
                serde_json::json!({"$count":"count"}),
            ]),
        };
        Ok(StepDecision::go_to::<
            QueryStep<AggregateDocumentsInput, AggregateDocumentsOperation>,
        >(&self.query, filters))
    }
}

struct AggregateDocumentsFlow {
    start: PrepareAggregateDocuments,
    query: Arc<QueryStep<AggregateDocumentsInput, AggregateDocumentsOperation>>,
    complete: CompleteAggregateDocuments,
}

impl AggregateDocumentsFlow {
    fn new(operation: AggregateDocumentsOperation) -> Result<Self, ValidationError> {
        let complete = CompleteAggregateDocuments;
        let config = QueryStepConfig::new(
            "AggregateDocuments",
            StepAnnotations::new(
                "aggregate-documents",
                "AggregateDocuments",
                "Count documents with the selected status.",
            ),
            operation,
            ConnectionRef::new("mongodb", CONNECTION_NAME),
            |input: &AggregateDocumentsInput| input.clone(),
            BTreeMap::from([("aggregated".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_aggregate_documents_step(config)?);
        Ok(Self {
            start: PrepareAggregateDocuments {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for AggregateDocumentsFlow {
    type StartInput = StatusRequest;

    fn flow_type(&self) -> &'static str {
        "RustMongoDBAggregateDocuments"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<AggregateDocumentsInput, AggregateDocumentsOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(AggregateDocumentsFlow::new(client.aggregate_documents())?)
}
#[test]
#[ignore = "requires the native MongoDB service and dexcli dev"]
fn reads_through_native_mongodb_and_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::CollectionFixture::new()?;
    let client = fixture.client()?;
    let result: DocumentSet = support::read_once(
        || AggregateDocumentsFlow::new(client.aggregate_documents()),
        StatusRequest {
            collection: fixture.collection.clone(),
            status: "active".into(),
        },
    )?;
    assert_eq!(result.documents.len(), 1);
    assert_eq!(
        result.documents[0]["count"],
        serde_json::json!({"$numberInt":"2"})
    );
    fixture.drop_collection()?;
    retries_credential_resolution_in_dex()
}

#[cfg(test)]
struct RecoveringCredential {
    attempts: std::sync::atomic::AtomicUsize,
    uri: dex_connectors_sdk::SecretString,
}
#[cfg(test)]
impl dex_connectors_sdk::CredentialProvider<dex_connectors_sdk::SecretString>
    for RecoveringCredential
{
    fn resolve(
        &self,
        _: &dex_connectors_sdk::Call<'_>,
    ) -> Result<dex_connectors_sdk::SecretString, dex_connectors_sdk::CredentialError> {
        if self
            .attempts
            .fetch_add(1, std::sync::atomic::Ordering::SeqCst)
            == 0
        {
            return Err("temporary credential outage".into());
        }
        Ok(self.uri.clone())
    }
}
#[cfg(test)]
fn retries_credential_resolution_in_dex() -> Result<(), Box<dyn Error>> {
    let fixture = support::fixture::CollectionFixture::new()?;
    let provider = Arc::new(RecoveringCredential {
        attempts: 0.into(),
        uri: dex_connectors_sdk::SecretString::new(std::env::var("MONGODB_CONNECTOR_TEST_URI")?),
    });
    let client = Arc::new(Client::new(
        dex_connector_mongodb::Config {
            database: "connector_test".into(),
            ..Default::default()
        },
        provider.clone(),
    )?);
    let result: DocumentSet = support::read_once(
        || AggregateDocumentsFlow::new(client.aggregate_documents()),
        StatusRequest {
            collection: fixture.collection.clone(),
            status: "active".into(),
        },
    )?;
    assert_eq!(
        provider.attempts.load(std::sync::atomic::Ordering::SeqCst),
        2
    );
    assert_eq!(
        result.documents[0]["count"],
        serde_json::json!({"$numberInt":"2"})
    );
    fixture.drop_collection()?;
    Ok(())
}
