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

// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Return metadata for the selected store."
struct ReturnStore;
impl Step for ReturnStore {
    type Input = QueryResult<Option<FileSearchStore>>;
    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}
// dex:group group-id:stores group-label:"Gemini File Search"
// dex:explanation text:"Select the first listed store, or complete on an empty page."
struct SelectStore {
    get: Arc<QueryStep<GetFileSearchStoreInput, GetFileSearchStoreOperation>>,
}
impl Step for SelectStore {
    type Input = QueryResult<Option<FileSearchStoresPage>>;
    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        if let Some(store) = result
            .value
            .and_then(|page| page.file_search_stores.into_iter().next())
        {
            Ok(StepDecision::go_to::<
                QueryStep<GetFileSearchStoreInput, GetFileSearchStoreOperation>,
            >(
                &self.get, GetFileSearchStoreInput { name: store.name }
            ))
        } else {
            Ok(StepDecision::graceful_complete(None::<FileSearchStore>))
        }
    }
}
struct InspectStore {
    list: QueryStep<ListFileSearchStoresInput, ListFileSearchStoresOperation>,
    select: SelectStore,
    complete: ReturnStore,
}
impl InspectStore {
    fn new(client: &Arc<Client>) -> Result<Self, ValidationError> {
        let reference = ConnectionRef::new("google", CONNECTION_NAME);
        let complete = ReturnStore;
        // dex:group group-id:stores group-label:"Gemini File Search"
        // dex:explanation text:"Look up the selected store by its resource name."
        let get = Arc::new(new_get_file_search_store_step(QueryStepConfig::new(
            "GetGeminiStore",
            StepAnnotations::new(
                "stores",
                "Gemini File Search",
                "Look up the selected store.",
            ),
            client.get_file_search_store(),
            reference.clone(),
            |input: &GetFileSearchStoreInput| input.clone(),
            BTreeMap::from([("found".into(), BranchTarget::to(&complete))]),
        ))?);
        let select = SelectStore { get };
        // dex:group group-id:stores group-label:"Gemini File Search"
        // dex:explanation text:"List the requested page of stores."
        let list = new_list_file_search_stores_step(QueryStepConfig::new(
            "ListGeminiStores",
            StepAnnotations::new("stores", "Gemini File Search", "List a page of stores."),
            client.list_file_search_stores(),
            reference,
            |input: &ListFileSearchStoresInput| input.clone(),
            BTreeMap::from([("listed".into(), BranchTarget::to(&select))]),
        ))?;
        Ok(Self {
            list,
            select,
            complete,
        })
    }
}
impl Flow for InspectStore {
    type StartInput = ListFileSearchStoresInput;
    fn flow_type(&self) -> &'static str {
        "RustInspectGeminiFileSearchStore"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.list)
            .and(&self.select)
            .and::<QueryStep<GetFileSearchStoreInput, GetFileSearchStoreOperation>>(
                &self.select.get,
            )
            .and(&self.complete)
    }
}
fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    support::serve(InspectStore::new(&Arc::new(Client::from_project(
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
            assert_eq!(request.method, "GET");
            let (url, status, body) = match attempt {
                0 => (
                    "/fileSearchStores?pageSize=1",
                    200,
                    r#"{"fileSearchStores":[{"name":"fileSearchStores/docs"}]}"#,
                ),
                1 => ("/fileSearchStores/docs", 503, ""),
                2 => (
                    "/fileSearchStores/docs",
                    200,
                    r#"{"name":"fileSearchStores/docs","displayName":"Manuals"}"#,
                ),
                _ => panic!("unexpected provider request"),
            };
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
    fn lookup_recovers_from_503() -> Result<(), Box<dyn Error>> {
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
        let store: FileSearchStore = support::read_once(
            || InspectStore::new(&client),
            ListFileSearchStoresInput {
                page_size: 1,
                ..Default::default()
            },
        )?;
        assert_eq!(store.display_name, "Manuals");
        assert_eq!(fixture.0.load(Ordering::SeqCst), 3);
        Ok(())
    }
}
