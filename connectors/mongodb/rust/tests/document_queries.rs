// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mongodb::*;
use dex_connectors_sdk::{
    Call, CallId, ConnectionRef, FailureKind, OperationRef, Query, QueryAttempt, SecretString,
    StaticCredentialProvider,
};
use mongodb::bson::{Document, doc, oid::ObjectId};
use serde_json::{Value, json};
use std::{collections::HashMap, sync::Arc, time::Duration};

fn client(uri: &str, max_documents: usize, max_response_bytes: usize) -> Arc<Client> {
    let provider = StaticCredentialProvider::new(HashMap::from([(
        ConnectionRef::new("mongodb", "mongodb"),
        SecretString::new(uri),
    )]));
    Arc::new(
        Client::new(
            Config {
                database: "connector_test".into(),
                timeout: Duration::from_secs(3),
                max_documents,
                max_response_bytes,
            },
            Arc::new(provider),
        )
        .unwrap(),
    )
}
fn call(name: &str) -> Call<'static> {
    Call::new(
        CallId::new("4a786bd5-c107-46b0-9712-c33d18cd5822"),
        ConnectionRef::new("mongodb", "mongodb"),
        OperationRef::new("mongodb", name),
    )
    .unwrap()
}
fn output(result: QueryAttempt<DocumentSet>, expected: &str) -> DocumentSet {
    match result {
        QueryAttempt::Branch { branch, value, .. } => {
            assert_eq!(branch, expected);
            value
        }
        _ => panic!("MongoDB query unexpectedly retried"),
    }
}
fn aggregate(
    client: &Arc<Client>,
    collection: &str,
    stages: Vec<Value>,
) -> QueryAttempt<DocumentSet> {
    client.aggregate_documents().invoke(
        &call("aggregateDocuments"),
        &AggregateDocumentsInput {
            collection: collection.into(),
            pipeline: Some(stages),
        },
    )
}
#[test]
fn rejects_invalid_pipelines_before_resolving_credentials() {
    let provider = StaticCredentialProvider::new(HashMap::new());
    let client = Arc::new(
        Client::new(
            Config {
                database: "connector_test".into(),
                ..Default::default()
            },
            Arc::new(provider),
        )
        .unwrap(),
    );
    for stages in [
        vec![],
        vec![Value::Null],
        vec![json!({"$limit":1,"$sort":{}})],
        vec![json!({"$out":"other"})],
        vec![json!({"$lookup":{"pipeline":[{"$merge":"other"}]}})],
        vec![json!({"$match":{"$where":"no"}})],
        vec![json!({"$sort":{}}); 21],
        vec![json!({"$match":{"v":"<".repeat(11000)}})],
        vec![json!({"$match":{"id":{"$oid":"bad"}}})],
    ] {
        let attempt = aggregate(&client, "orders", stages);
        assert!(
            matches!(attempt,QueryAttempt::Branch{ref branch,failure:Some(ref failure),..} if branch=="defect" && failure.kind==FailureKind::Validation)
        );
    }
    assert!(
        matches!(aggregate(&client,"orders",vec![json!({"$limit":1})]),QueryAttempt::Retry{failure,..} if failure.kind==FailureKind::Transport && failure.operation=="aggregateDocuments")
    );
}
#[test]
fn invalid_uri_selects_authentication_defect() {
    let attempt = client("invalid", 1, 1024).find_documents().invoke(
        &call("findDocuments"),
        &FindDocumentsInput {
            collection: "orders".into(),
            filter: Value::Null,
        },
    );
    assert!(
        matches!(attempt,QueryAttempt::Branch{ref branch,failure:Some(ref failure),..} if branch=="defect" && failure.kind==FailureKind::Authentication)
    );
}
#[test]
#[ignore = "requires MONGODB_CONNECTOR_TEST_URI"]
fn reads_canonical_bson_and_preserves_bounded_prefix() {
    let uri = std::env::var("MONGODB_CONNECTOR_TEST_URI").expect("native MongoDB URI");
    let name = format!("rust_{}", ObjectId::new().to_hex());
    let environment = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .unwrap();
    let driver = environment.block_on(async { mongodb::Client::with_uri_str(&uri).await.unwrap() });
    let collection = driver
        .database("connector_test")
        .collection::<Document>(&name);
    environment.block_on(async {
        collection
            .insert_many([
                doc! {"status":"active","n":3i64,"2":0,"10":1},
                doc! {"status":"active","n":4i64,"2":1,"10":0},
                doc! {"status":"other","uri":&uri},
            ])
            .await
            .unwrap()
    });
    let bounded = client(&uri, 1, 4096);
    let find = |filter| {
        bounded.find_documents().invoke(
            &call("findDocuments"),
            &FindDocumentsInput {
                collection: name.clone(),
                filter,
            },
        )
    };
    let found = output(find(json!({"n":{"$numberLong":"3"}})), "found");
    assert_eq!(found.documents[0]["n"], json!({"$numberLong":"3"}));
    assert_eq!(
        output(find(json!({"status":"active"})), "truncated")
            .documents
            .len(),
        1
    );
    assert!(
        output(find(json!({"status":"other"})), "defect")
            .documents
            .is_empty()
    );
    let pipeline = vec![
        json!({"$match":{"status":"active"}}),
        json!({"$sort":{"2":1,"10":1}}),
        json!({"$project":{"_id":0,"n":1}}),
    ];
    let prefix = output(aggregate(&bounded, &name, pipeline.clone()), "truncated");
    assert_eq!(prefix.documents[0]["n"], json!({"$numberLong":"4"}));
    assert!(
        output(aggregate(&client(&uri, 2, 2), &name, pipeline), "truncated")
            .documents
            .is_empty()
    );
    assert!(
        output(
            aggregate(&bounded, &name, vec![json!({"$count":1})]),
            "providerRejected"
        )
        .documents
        .is_empty()
    );
    environment.block_on(async {
        collection.drop().await.unwrap();
        driver.shutdown().await;
    });
}
