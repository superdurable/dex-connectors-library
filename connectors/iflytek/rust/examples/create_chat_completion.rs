// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

use dex_connector_iflytek::{
    ChatCompletion, CreateChatCompletionInput, CreateChatCompletionOperation,
    new_create_chat_completion_step,
};
use dex_connectors_sdk::dex_sdk::{
    BlobCache, BlobCacheConfig, Context, Flow, HandlerResult, Registry, Step, StepDecision,
    StepList, Worker, WorkerOptions,
};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};

const CONNECTION_NAME: &str = "iflytek";

// dex:group group-id:spark-chat group-label:"Spark chat"
// dex:explanation text:"Complete with the provider's chat completion."
struct ReturnChatCompletion;

impl Step for ReturnChatCompletion {
    type Input = QueryResult<Option<ChatCompletion>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct SparkChatFlow {
    query: QueryStep<CreateChatCompletionInput, CreateChatCompletionOperation>,
    complete: ReturnChatCompletion,
}

impl SparkChatFlow {
    fn new(operation: CreateChatCompletionOperation) -> Result<Self, ValidationError> {
        let complete = ReturnChatCompletion;
        let config = QueryStepConfig::new(
            "CreateChatCompletion",
            StepAnnotations::new("spark-chat", "Spark chat", "Read the chat completion."),
            operation,
            ConnectionRef::new("iflytek", CONNECTION_NAME),
            |input: &CreateChatCompletionInput| input.clone(),
            BTreeMap::from([("completed".to_owned(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_create_chat_completion_step(config)?,
            complete,
        })
    }
}

impl Flow for SparkChatFlow {
    type StartInput = CreateChatCompletionInput;

    fn flow_type(&self) -> &'static str {
        "RustSparkSparkChat"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let flow = SparkChatFlow::new(CreateChatCompletionOperation::from_project(
        &project,
        CONNECTION_NAME,
    )?)?;
    let registry = Registry::new().register(flow)?;
    let directory = tempfile::tempdir()?;
    let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
        directory.path(),
        16 << 20,
        1000,
    )?)?);
    let address =
        std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
    let worker = Worker::try_new(
        registry,
        Arc::clone(&cache),
        WorkerOptions::new().server_address(address),
    )?;
    let result = worker.start();
    cache.close()?;
    result?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::dex_sdk::{Client, ClientOptions, FlowStatus};
    use serde_json::json;
    use std::io::Write;
    use std::time::{Duration, SystemTime, UNIX_EPOCH};
    use tiny_http::{Response, Server};

    #[test]
    fn spark_chat_retries_and_completes() -> Result<(), Box<dyn Error>> {
        let server = Server::http("127.0.0.1:0").map_err(|e| e.to_string())?;
        let mut settings = tempfile::NamedTempFile::new()?;
        let configuration = json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"iflytek","connectionName":"iflytek","provider":"iflytek","modulePath":"github.com/superdurable/dex-connectors-library/connectors/iflytek/go",
            "configuration":{"baseUrl":format!("http://{}",server.server_addr()),"model":"pro-128k","maxOutputTokens":1024,"timeout":"14.5s500ms","maxResponseBytes":0},
            "credentials":{"apiPassword":"example-password"}
        }]});
        settings.write_all(&serde_json::to_vec(&configuration)?)?;
        let project = dex_connectors_sdk::projectconfig::load_dex_web_project(settings.path())?;
        let new_flow = || -> Result<_, Box<dyn Error>> {
            Ok(SparkChatFlow::new(
                CreateChatCompletionOperation::from_project(&project, CONNECTION_NAME)?,
            )?)
        };
        let provider = std::thread::spawn(move || {
            for index in 0..3 {
                let mut request = server
                    .recv_timeout(Duration::from_secs(30))
                    .unwrap()
                    .expect("expected Spark request");
                assert_eq!(request.url(), "/v1/chat/completions");
                assert_eq!(request.method().as_str(), "POST");
                assert_eq!(
                    request
                        .headers()
                        .iter()
                        .find(|h| h.field.equiv("Authorization"))
                        .unwrap()
                        .value
                        .as_str(),
                    "Bearer example-password"
                );
                let payload: serde_json::Value =
                    serde_json::from_reader(request.as_reader()).unwrap();
                assert_eq!(
                    payload,
                    json!({"model":"pro-128k","messages":[{"role":"user","content":"你好"}],"stream":false,"max_tokens":1024})
                );
                let status = if index == 1 { 503 } else { 200 };
                let body = if index == 0 {
                    r#"{"code":11202}"#
                } else {
                    r#"{"code":0,"choices":[{"message":{"role":"assistant","content":"你好！"}}],"usage":{"prompt_tokens":9007199254740993,"completion_tokens":3,"total_tokens":9223372036854775807}}"#
                };
                request
                    .respond(Response::from_string(body).with_status_code(status))
                    .expect("local Spark reply");
            }
        });
        let registry = Registry::new().register(new_flow()?)?;
        let directory = tempfile::tempdir()?;
        let cache = Arc::new(BlobCache::open(BlobCacheConfig::new(
            directory.path(),
            16 << 20,
            1000,
        )?)?);
        let address =
            std::env::var("DEX_FLOW_SERVICE_ADDRESS").unwrap_or_else(|_| "127.0.0.1:8801".into());
        let worker = Arc::new(Worker::try_new(
            registry.clone(),
            cache.clone(),
            WorkerOptions::new().server_address(&address),
        )?);
        let client = Client::try_new(
            registry,
            cache.clone(),
            ClientOptions::new().server_address(address),
        )?;
        let running_worker = worker.clone();
        let thread = std::thread::spawn(move || running_worker.start());
        let verification = (|| -> Result<(), Box<dyn Error>> {
            tokio::runtime::Builder::new_current_thread()
                .enable_all()
                .build()?
                .block_on(async {
                    tokio::time::timeout(Duration::from_secs(30), worker.wait_pull_registered())
                        .await
                })??;
            let flow_id = format!(
                "rust-spark-chat-{}",
                SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos()
            );
            client.start_flow(
                &new_flow()?,
                &flow_id,
                CreateChatCompletionInput {
                    prompt: "你好".into(),
                },
            )?;
            let result = client.wait_for_flow_with_timeout(&flow_id, Duration::from_secs(30))?;
            assert_eq!(
                result.status(),
                FlowStatus::Completed,
                "{:?}",
                result.error_message()
            );
            let output: ChatCompletion = result.single_output()?;

            assert_eq!(output.content, "你好！");
            assert_eq!(output.model, "pro-128k");
            assert_eq!(output.prompt_tokens, 9007199254740993);
            assert_eq!(output.completion_tokens, 3);
            assert_eq!(output.total_tokens, i64::MAX);
            Ok(())
        })();
        worker.stop();
        thread.join().expect("Worker thread")?;
        cache.close()?;
        provider.join().expect("provider request assertions");
        verification
    }
}
