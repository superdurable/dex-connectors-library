// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;
use dex_connector_google_gemini::*;
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, MutationResult, MutationStep, MutationStepConfig, StepAnnotations,
    ValidationError,
    dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList},
};
use std::{collections::BTreeMap, error::Error, sync::Arc};

const CONNECTION_NAME: &str = "gemini-api";

// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Return the deleted resource name."
struct ReturnDeletedStore;
impl Step for ReturnDeletedStore {
    type Input = MutationResult<Option<DeleteFileSearchStoreOutput>>;
    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}
type CreatedStore = MutationResult<Option<FileSearchStore>>;
struct TemporaryStore {
    create: MutationStep<CreateFileSearchStoreInput, CreateFileSearchStoreOperation>,
    delete: MutationStep<CreatedStore, DeleteFileSearchStoreOperation>,
    complete: ReturnDeletedStore,
}
impl TemporaryStore {
    fn new(client: &Arc<Client>) -> Result<Self, ValidationError> {
        let reference = ConnectionRef::new("google", CONNECTION_NAME);
        let complete = ReturnDeletedStore;
        // dex:group group-id:stores group-label:"Gemini File Search"
        // dex:explanation text:"Delete the empty store identified by Gemini's creation response."
        let delete = new_delete_file_search_store_step(MutationStepConfig::new(
            "DeleteTemporaryGeminiStore",
            StepAnnotations::new("stores", "Gemini File Search", "Delete the empty store."),
            client.delete_file_search_store(),
            reference.clone(),
            |result: &CreatedStore| DeleteFileSearchStoreInput {
                name: result
                    .value
                    .as_ref()
                    .map(|store| store.name.clone())
                    .unwrap_or_default(),
                force: false,
            },
            BTreeMap::from([("deleted".into(), BranchTarget::to(&complete))]),
        ))?;
        // dex:group group-id:stores group-label:"Gemini File Search"
        // dex:explanation text:"Create an empty File Search store with the requested display name."
        let create = new_create_file_search_store_step(MutationStepConfig::new(
            "CreateTemporaryGeminiStore",
            StepAnnotations::new("stores", "Gemini File Search", "Create an empty store."),
            client.create_file_search_store(),
            reference,
            |input: &CreateFileSearchStoreInput| input.clone(),
            BTreeMap::from([("created".into(), BranchTarget::to(&delete))]),
        ))?;
        Ok(Self {
            create,
            delete,
            complete,
        })
    }
}
impl Flow for TemporaryStore {
    type StartInput = CreateFileSearchStoreInput;
    fn flow_type(&self) -> &'static str {
        "RustTemporaryGeminiFileSearchStore"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.create)
            .and(&self.delete)
            .and(&self.complete)
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    support::serve(TemporaryStore::new(&Arc::new(Client::from_project(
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
    struct StoreFixture(AtomicUsize);
    impl ProviderHttpTransport for StoreFixture {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            let attempt = self.0.fetch_add(1, Ordering::SeqCst);
            let (method, url, status, body) = match attempt {
                0 => ("POST", "/fileSearchStores", 503, ""),
                1 => (
                    "POST",
                    "/fileSearchStores",
                    201,
                    r#"{"name":"fileSearchStores/temp","displayName":"Temporary"}"#,
                ),
                2 => ("DELETE", "/fileSearchStores/temp", 503, ""),
                3 => ("DELETE", "/fileSearchStores/temp", 204, ""),
                _ => panic!("unexpected provider request"),
            };
            assert_eq!(request.method, method);
            if method == "POST" {
                assert_eq!(
                    serde_json::from_slice::<serde_json::Value>(&request.body).unwrap(),
                    serde_json::json!({"displayName":"Temporary"})
                );
            }
            assert_eq!(
                request.url,
                format!("https://generativelanguage.googleapis.com/v1beta{url}")
            );
            Ok(ProviderHttpResponse::new(
                status,
                ResponseHeaders::new(vec![]),
                Box::new(Cursor::new(body.as_bytes())),
            ))
        }
    }
    #[test]
    fn create_and_delete_recover_from_503() -> Result<(), Box<dyn Error>> {
        let fixture = Arc::new(StoreFixture(AtomicUsize::new(0)));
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
        let store: DeleteFileSearchStoreOutput = support::read_once(
            || TemporaryStore::new(&client),
            CreateFileSearchStoreInput {
                display_name: "Temporary".into(),
                ..Default::default()
            },
        )?;
        assert_eq!(store.name, "fileSearchStores/temp");
        assert_eq!(fixture.0.load(Ordering::SeqCst), 4);
        Ok(())
    }
}
