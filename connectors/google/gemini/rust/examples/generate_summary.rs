// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_gemini::*;
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
    dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList},
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "gemini-api";

// dex:group group-id:generation group-label:"Gemini"
// dex:explanation text:"Return Gemini's visible candidate text."
struct ReturnGeneratedText;
impl Step for ReturnGeneratedText {
    type Input = QueryResult<Option<GenerateContentResponse>>;
    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(
            result.value.map(|response| response.text),
        ))
    }
}
struct Summarize {
    generate: QueryStep<String, GenerateContentOperation>,
    complete: ReturnGeneratedText,
}
impl Summarize {
    fn new(client: &Arc<Client>) -> Result<Self, ValidationError> {
        let complete = ReturnGeneratedText;
        // dex:group group-id:generation group-label:"Gemini"
        // dex:explanation text:"Summarize the supplied text using the connection's model."
        let generate = new_generate_content_step(QueryStepConfig::new(
            "GenerateGeminiSummary",
            StepAnnotations::new("generation", "Gemini", "Generate a concise summary."),
            client.generate_content(),
            ConnectionRef::new("google", CONNECTION_NAME),
            |input: &String| GenerateContentRequest {
                system_instruction: "Summarize the supplied text in one sentence.".into(),
                contents: vec![Content {
                    role: "user".into(),
                    parts: vec![Part {
                        text: input.clone(),
                    }],
                }],
                ..Default::default()
            },
            BTreeMap::from([("generated".into(), BranchTarget::to(&complete))]),
        ))?;
        Ok(Self { generate, complete })
    }
}
impl Flow for Summarize {
    type StartInput = String;
    fn flow_type(&self) -> &'static str {
        "RustGeminiSummarize"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.generate).and(&self.complete)
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    support::serve(Summarize::new(&Arc::new(Client::from_project(
        &project,
        CONNECTION_NAME,
    )?))?)
}
#[cfg(test)]
mod tests {
    use super::*;
    use dex_connectors_sdk::{SecretString, StaticCredentialProvider, providerhttp::*};
    use std::{
        collections::HashMap,
        io::Cursor,
        sync::atomic::{AtomicUsize, Ordering},
        time::Duration,
    };
    struct GenerateFixture(AtomicUsize);
    impl ProviderHttpTransport for GenerateFixture {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let attempt = self.0.fetch_add(1, Ordering::SeqCst);
            assert_eq!(request.method, "POST");
            assert_eq!(
                request.url,
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
            );
            let payload: serde_json::Value = serde_json::from_slice(&request.body).unwrap();
            assert_eq!(
                payload["contents"][0]["parts"][0]["text"],
                "The manual was updated."
            );
            assert_eq!(
                payload["systemInstruction"]["parts"][0]["text"],
                "Summarize the supplied text in one sentence."
            );
            let (status, body) = match attempt {
                0 => (503, ""),
                1 => (
                    200,
                    r#"{"candidates":[{"finishReason":"STOP","content":{"parts":[{"thought":true,"text":"internal"},{"text":"Manual updated."}]}}]}"#,
                ),
                _ => panic!("unexpected generation request"),
            };
            Ok(ProviderHttpResponse::new(
                status,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(body.as_bytes())),
            ))
        }
    }
    #[test]
    fn generation_recovers_from_503() -> Result<(), Box<dyn Error>> {
        let fixture = Arc::new(GenerateFixture(AtomicUsize::new(0)));
        let http = ProviderHttpClient::with_transport(fixture.clone(), Duration::from_secs(5))?;
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            ConnectionRef::new("google", CONNECTION_NAME),
            Credentials {
                api_key: SecretString::new("test-key"),
            },
        )]));
        let client = Arc::new(Client::with_http_client(
            Config::default(),
            Arc::new(credentials),
            http,
        )?);
        let text: String = support::read_once(
            || Summarize::new(&client),
            "The manual was updated.".to_owned(),
        )?;
        assert_eq!(text, "Manual updated.");
        assert_eq!(fixture.0.load(Ordering::SeqCst), 2);
        Ok(())
    }
}
