// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{Client, DocumentSet, valid_name};
use dex_connectors_sdk::{Call, Failure, FailureKind, QueryAttempt, Receipt};
use futures_util::TryStreamExt;
use mongodb::{
    bson::{Bson, Document, doc},
    error::{Error, ErrorKind},
    options::ClientOptions,
};
use serde_json::Value;
use std::thread;

pub(crate) enum Command {
    Find(Document),
    Aggregate(Vec<Document>),
}

impl Command {
    pub(crate) fn find(filter: &Value) -> Option<Self> {
        if filter.is_null() {
            return Some(Self::Find(Document::new()));
        }
        decode_document(filter, false).map(Self::Find)
    }
    pub(crate) fn aggregate(stages: &[Value], max_documents: usize) -> Option<Self> {
        if stages.is_empty() || stages.len() > 20 {
            return None;
        }
        let mut pipeline = Vec::with_capacity(stages.len() + 1);
        for stage in stages {
            let fields = stage.as_object()?;
            if fields.len() != 1
                || !matches!(
                    fields.keys().next()?.as_str(),
                    "$match"
                        | "$project"
                        | "$group"
                        | "$sort"
                        | "$limit"
                        | "$skip"
                        | "$unwind"
                        | "$addFields"
                        | "$count"
                        | "$lookup"
                        | "$facet"
                        | "$replaceRoot"
                        | "$replaceWith"
                )
            {
                return None;
            }
            pipeline.push(decode_document(stage, true)?);
        }
        pipeline.push(doc! {"$limit":max_documents as i64+1});
        Some(Self::Aggregate(pipeline))
    }
}

fn decode_document(value: &Value, pipeline: bool) -> Option<Document> {
    if !value.is_object() {
        return None;
    }
    let json = serde_json::to_string(value).ok()?;
    // Go escapes HTML and Unicode line separators when checking the encoded filter or stage.
    let bytes = json.len()
        + json
            .bytes()
            .filter(|b| matches!(b, b'<' | b'>' | b'&'))
            .count()
            * 5
        + json
            .chars()
            .filter(|c| matches!(c, '\u{2028}' | '\u{2029}'))
            .count()
            * 3;
    if bytes > 65536 || has_forbidden_key(value, pipeline) {
        return None;
    }
    let mut sorted = value.clone();
    sorted.sort_all_objects();
    match Bson::try_from(sorted).ok()? {
        Bson::Document(doc) => Some(doc),
        _ => None,
    }
}
fn has_forbidden_key(value: &Value, pipeline: bool) -> bool {
    match value {
        Value::Object(fields) => fields.iter().any(|(key, child)| {
            matches!(key.as_str(), "$where" | "$function" | "$accumulator")
                || pipeline && matches!(key.as_str(), "$out" | "$merge")
                || has_forbidden_key(child, pipeline)
        }),
        Value::Array(items) => items.iter().any(|child| has_forbidden_key(child, pipeline)),
        _ => false,
    }
}

pub(crate) struct DocumentRead<'a> {
    client: &'a Client,
    operation: &'static str,
    success: &'static str,
}
impl<'a> DocumentRead<'a> {
    pub(crate) fn new(client: &'a Client, operation: &'static str, success: &'static str) -> Self {
        Self {
            client,
            operation,
            success,
        }
    }
    pub(crate) fn invoke(
        &self,
        call: &Call<'_>,
        collection: &str,
        command: Option<Command>,
    ) -> QueryAttempt<DocumentSet> {
        let Some(command) = command.filter(|_| valid_name(collection, true)) else {
            return self.failed(
                "defect",
                FailureKind::Validation,
                "Invalid MongoDB document query",
            );
        };
        let credential = match self.client.credentials.resolve(call) {
            Ok(secret) => secret,
            Err(_) => return self.retry(FailureKind::Transport),
        };
        let uri = credential.reveal();
        if uri.len() > 4096
            || uri.contains(['\0', '\r', '\n'])
            || !(uri.starts_with("mongodb://") || uri.starts_with("mongodb+srv://"))
        {
            return self.failed("defect", FailureKind::Authentication, "Invalid MongoDB URI");
        }
        // Dex can invoke a synchronous Query on a Tokio thread. Drive the native cursor on its own executor.
        thread::scope(|scope| {
            let read = thread::Builder::new()
                .name("mongodb-query".into())
                .spawn_scoped(scope, || {
                    let Ok(executor) = tokio::runtime::Builder::new_current_thread()
                        .enable_all()
                        .build()
                    else {
                        return self.retry(FailureKind::Transport);
                    };
                    executor.block_on(async {
                        match tokio::time::timeout(
                            self.client.config.timeout,
                            self.read(uri, collection, command),
                        )
                        .await
                        {
                            Ok(Ok(outcome)) => outcome,
                            Ok(Err(error)) => self.classify(&error),
                            Err(_) => self.retry(FailureKind::Transport),
                        }
                    })
                });
            match read {
                Ok(task) => task
                    .join()
                    .unwrap_or_else(|panic| std::panic::resume_unwind(panic)),
                Err(_) => self.retry(FailureKind::Transport),
            }
        })
    }
    async fn read(
        &self,
        uri: &str,
        collection: &str,
        command: Command,
    ) -> Result<QueryAttempt<DocumentSet>, Error> {
        let mut options = ClientOptions::parse(uri).await?;
        options.server_selection_timeout = Some(self.client.config.timeout);
        options.connect_timeout = Some(self.client.config.timeout);
        let driver = mongodb::Client::with_options(options)?;
        let selection = driver
            .database(&self.client.config.database)
            .collection::<Document>(collection);
        let outcome = self.read_cursor(uri, selection, command).await;
        driver.shutdown().immediate(true).await;
        outcome
    }
    async fn read_cursor(
        &self,
        uri: &str,
        collection: mongodb::Collection<Document>,
        command: Command,
    ) -> Result<QueryAttempt<DocumentSet>, Error> {
        let config = &self.client.config;
        let mut cursor = match command {
            Command::Find(filter) => {
                collection
                    .find(filter)
                    .limit(config.max_documents as i64 + 1)
                    .await?
            }
            Command::Aggregate(stages) => collection.aggregate(stages).await?,
        };
        let mut output = DocumentSet::default();
        let mut bytes = 0;
        let quoted = Value::String(uri.to_owned()).to_string();
        let credential_text = &quoted[1..quoted.len() - 1];
        while let Some(document) = cursor.try_next().await? {
            if output.documents.len() >= config.max_documents {
                return Ok(self.truncated(output));
            }
            let value = Bson::Document(document).into_canonical_extjson();
            let Ok(encoded) = serde_json::to_string(&value) else {
                return Ok(self.invalid_response());
            };
            if encoded.contains(credential_text) {
                return Ok(self.failed(
                    "defect",
                    FailureKind::Authentication,
                    "MongoDB result contained a credential",
                ));
            }
            if encoded.len() > config.max_response_bytes - bytes {
                return Ok(self.truncated(output));
            }
            let Value::Object(fields) = value else {
                return Ok(self.invalid_response());
            };
            bytes += encoded.len();
            output.documents.push(fields);
        }
        Ok(QueryAttempt::branch(
            self.success,
            output,
            Receipt::default(),
            None,
        ))
    }
    fn classify(&self, error: &Error) -> QueryAttempt<DocumentSet> {
        if [
            "NetworkError",
            "NetworkTimeoutError",
            "ExceededTimeLimitError",
        ]
        .iter()
        .any(|label| error.contains_label(*label))
        {
            return self.retry(FailureKind::Transport);
        }
        match &*error.kind {
            ErrorKind::Command(cmd) if cmd.code == 50 || cmd.code_name == "MaxTimeMSExpired" => {
                self.retry(FailureKind::Transport)
            }
            ErrorKind::Command(_) if error.contains_label("RetryableReadError") => {
                self.retry(FailureKind::Availability)
            }
            ErrorKind::Command(_) | ErrorKind::Authentication { .. } => self.failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "MongoDB rejected the document query",
            ),
            ErrorKind::InvalidArgument { .. } | ErrorKind::InvalidTlsConfig { .. } => self.failed(
                "defect",
                FailureKind::Validation,
                "MongoDB connection URI was rejected",
            ),
            ErrorKind::BsonDeserialization(_) | ErrorKind::InvalidResponse { .. } => {
                self.invalid_response()
            }
            _ => self.retry(FailureKind::Transport),
        }
    }
    fn invalid_response(&self) -> QueryAttempt<DocumentSet> {
        self.failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Invalid MongoDB document response",
        )
    }
    fn truncated(&self, output: DocumentSet) -> QueryAttempt<DocumentSet> {
        QueryAttempt::branch(
            "truncated",
            output,
            Receipt::default(),
            Some(Failure::new(
                FailureKind::ResponseTooLarge,
                "mongodb",
                self.operation,
                "MongoDB result limit was reached",
            )),
        )
    }
    fn failed(&self, branch: &str, kind: FailureKind, message: &str) -> QueryAttempt<DocumentSet> {
        QueryAttempt::branch(
            branch,
            DocumentSet::default(),
            Receipt::default(),
            Some(Failure::new(kind, "mongodb", self.operation, message)),
        )
    }
    fn retry(&self, kind: FailureKind) -> QueryAttempt<DocumentSet> {
        QueryAttempt::retry(
            Failure::new(
                kind,
                "mongodb",
                self.operation,
                "MongoDB read is temporarily unavailable",
            ),
            0.0,
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::Config;
    use dex_connectors_sdk::StaticCredentialProvider;
    use mongodb::bson;
    use std::{collections::HashMap, sync::Arc};

    #[test]
    fn classifies_mongodb_timeout_and_bson_decode_errors() {
        let provider = StaticCredentialProvider::new(HashMap::new());
        let client = Client::new(
            Config {
                database: "db".into(),
                ..Default::default()
            },
            Arc::new(provider),
        )
        .unwrap();
        let read = DocumentRead::new(&client, "aggregateDocuments", "aggregated");
        for command in [
            doc! {"code":50,"errmsg":"expired"},
            doc! {"code":1,"codeName":"MaxTimeMSExpired","errmsg":"expired"},
        ] {
            let error = ErrorKind::Command(bson::from_document(command).unwrap()).into();
            assert!(
                matches!(read.classify(&error),QueryAttempt::Retry{failure,..} if failure.kind==FailureKind::Transport)
            );
        }
        let malformed = bson::from_document::<String>(doc! {"n":1})
            .unwrap_err()
            .into();
        assert!(
            matches!(read.classify(&malformed),QueryAttempt::Branch{branch,failure:Some(failure),value,..}
            if branch=="invalidResponse" && failure.kind==FailureKind::Protocol && value.documents.is_empty())
        );
    }
}
