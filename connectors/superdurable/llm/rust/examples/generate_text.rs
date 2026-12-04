// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_superdurable_llm::{GenerateTextQuery, new_generate_text_step};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
    dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList},
    textgen::{TextGenerationRequest, TextGenerationResponse},
};
use std::{collections::BTreeMap, error::Error};

const CONNECTION_NAME: &str = "llm";

// dex:group group-id:llm group-label:"LLM"
// dex:explanation text:"Return the generated text and usage."
struct ReturnGeneration;
impl Step for ReturnGeneration {
    type Input = QueryResult<Option<TextGenerationResponse>>;
    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

struct GenerateTextFlow {
    query: QueryStep<TextGenerationRequest, GenerateTextQuery>,
    complete: ReturnGeneration,
}
impl GenerateTextFlow {
    fn new(operation: GenerateTextQuery) -> Result<Self, ValidationError> {
        let complete = ReturnGeneration;
        let config = QueryStepConfig::new(
            "GenerateText",
            StepAnnotations::new("llm", "LLM", "Generate text with the configured provider."),
            operation,
            ConnectionRef::new("llm", CONNECTION_NAME),
            |request: &TextGenerationRequest| request.clone(),
            BTreeMap::from([("generated".into(), BranchTarget::to(&complete))]),
        );
        Ok(Self {
            query: new_generate_text_step(config)?,
            complete,
        })
    }
}
impl Flow for GenerateTextFlow {
    type StartInput = TextGenerationRequest;
    fn flow_type(&self) -> &'static str {
        "RustGenerateText"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.query).and(&self.complete)
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    support::serve(GenerateTextFlow::new(GenerateTextQuery::from_project(
        &project,
        CONNECTION_NAME,
    )?)?)
}

#[test]
fn retries_with_fresh_credentials_and_returns_generation() -> Result<(), Box<dyn Error>> {
    use dex_connector_superdurable_llm::connection::GenerationConnection;
    use dex_connectors_sdk::{Call, CredentialError, CredentialProvider, SecretString};
    use std::{
        io::{BufRead, BufReader, Read, Write},
        net::TcpListener,
        sync::{
            Arc,
            atomic::{AtomicUsize, Ordering},
        },
        thread,
    };
    struct Keys(AtomicUsize);
    impl CredentialProvider<SecretString> for Keys {
        fn resolve(&self, _: &Call<'_>) -> Result<SecretString, CredentialError> {
            Ok(SecretString::new(format!(
                "fixture-{}",
                self.0.fetch_add(1, Ordering::SeqCst) + 1
            )))
        }
    }
    let keys = Arc::new(Keys(AtomicUsize::new(0)));
    let listener = TcpListener::bind("127.0.0.1:0")?;
    let url = format!("http://{}/v1", listener.local_addr()?);
    let peer = thread::spawn(move || {
        for attempt in 1..=2 {
            let (mut socket, _) = listener.accept().unwrap();
            let mut reader = BufReader::new(&mut socket);
            let mut line = String::new();
            reader.read_line(&mut line).unwrap();
            assert_eq!(line, "POST /v1/responses HTTP/1.1\r\n");
            let mut length = None;
            let mut authorized = false;
            loop {
                line.clear();
                assert_ne!(reader.read_line(&mut line).unwrap(), 0);
                if line == "\r\n" {
                    break;
                }
                let (k, v) = line.split_once(':').unwrap();
                if k.eq_ignore_ascii_case("Authorization") {
                    authorized = v.trim() == format!("Bearer fixture-{attempt}");
                }
                if k.eq_ignore_ascii_case("Content-Length") {
                    length = Some(v.trim().parse::<usize>().unwrap());
                }
            }
            assert!(authorized);
            let mut body = vec![0; length.unwrap()];
            reader.read_exact(&mut body).unwrap();
            let reply = r#"{"status":"completed","model":"demo","output":[{"type":"message","content":[{"type":"output_text","text":"Hello Dex"}]}]}"#;
            let status = if attempt == 1 {
                "503 Unavailable"
            } else {
                "200 OK"
            };
            write!(socket,"HTTP/1.1 {status}\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: {}\r\n\r\n{reply}",reply.len()).unwrap();
        }
    });
    let output: TextGenerationResponse = support::read_once(
        || {
            let connection = GenerationConnection::from_configuration(
                serde_json::json!({"provider":"openai-compatible","openaiCompatibleApi":"responses","baseUrl":url,"model":"demo"}),
            )?;
            GenerateTextFlow::new(GenerateTextQuery::new(connection, keys.clone()))
        },
        serde_json::from_value(serde_json::json!({"messages":[{"role":"user","text":"Hello"}]}))?,
    )?;
    peer.join().unwrap();
    assert_eq!(keys.0.load(Ordering::SeqCst), 2);
    assert_eq!(output.text, "Hello Dex");
    assert_eq!(output.served_model, "demo");
    Ok(())
}
