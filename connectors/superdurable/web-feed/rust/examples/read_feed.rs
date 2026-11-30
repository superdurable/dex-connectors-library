// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

mod support;

use dex_connector_superdurable_web_feed::{
    Client, Feed, ReadFeedInput, ReadFeedOperation, new_read_feed_step,
};
use dex_connectors_sdk::dex_sdk::{Context, Flow, HandlerResult, Step, StepDecision, StepList};
use dex_connectors_sdk::{
    BranchTarget, ConnectionRef, QueryResult, QueryStep, QueryStepConfig, StepAnnotations,
    ValidationError,
};
use std::collections::BTreeMap;
use std::error::Error;
use std::sync::Arc;

const CONNECTION_NAME: &str = "web-feed-public";

/// Selection entered when starting this Flow in Dex Web.
#[derive(Clone, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct FeedRequest {
    url: String,
    limit: i64,
}

// dex:group group-id:webfeed group-label:"WebFeed"
// dex:explanation text:"Complete the Flow with the selected WebFeed result."
struct CompleteReadFeed;

impl Step for CompleteReadFeed {
    type Input = QueryResult<Option<Feed>>;

    fn execute(&self, _: &mut Context, result: Self::Input) -> HandlerResult<StepDecision> {
        Ok(StepDecision::graceful_complete(result.value))
    }
}

// dex:group group-id:webfeed group-label:"WebFeed"
// dex:explanation text:"Map the caller's selection to the WebFeed query."
struct PrepareReadFeed {
    query: Arc<QueryStep<ReadFeedInput, ReadFeedOperation>>,
}
impl Step for PrepareReadFeed {
    type Input = FeedRequest;
    fn execute(&self, _: &mut Context, input: Self::Input) -> HandlerResult<StepDecision> {
        let filters = ReadFeedInput {
            url: input.url,
            limit: input.limit,
            ..Default::default()
        };
        Ok(StepDecision::go_to::<
            QueryStep<ReadFeedInput, ReadFeedOperation>,
        >(&self.query, filters))
    }
}

struct ReadFeedFlow {
    start: PrepareReadFeed,
    query: Arc<QueryStep<ReadFeedInput, ReadFeedOperation>>,
    complete: CompleteReadFeed,
}

impl ReadFeedFlow {
    fn new(operation: ReadFeedOperation) -> Result<Self, ValidationError> {
        let complete = CompleteReadFeed;
        let config = QueryStepConfig::new(
            "ReadFeed",
            StepAnnotations::new("web-feed", "ReadFeed", "Read the feed entries."),
            operation,
            ConnectionRef::new("web-feed", CONNECTION_NAME),
            |input: &ReadFeedInput| input.clone(),
            BTreeMap::from([("read".to_owned(), BranchTarget::to(&complete))]),
        );
        let query = Arc::new(new_read_feed_step(config)?);
        Ok(Self {
            start: PrepareReadFeed {
                query: query.clone(),
            },
            query,
            complete,
        })
    }
}

impl Flow for ReadFeedFlow {
    type StartInput = FeedRequest;

    fn flow_type(&self) -> &'static str {
        "RustReadPublicFeed"
    }
    fn steps(&self) -> StepList<'_, Self::StartInput> {
        StepList::start(&self.start)
            .and::<QueryStep<ReadFeedInput, ReadFeedOperation>>(&self.query)
            .and(&self.complete)
    }
}

fn main() -> Result<(), Box<dyn Error>> {
    let project = dex_connectors_sdk::projectconfig::load_from_environment()?;
    let client = Arc::new(Client::from_project(&project, CONNECTION_NAME)?);
    support::serve(ReadFeedFlow::new(client.read_feed())?)
}

#[cfg(test)]
struct FeedSite(std::sync::atomic::AtomicUsize);
#[cfg(test)]
impl dex_connector_superdurable_web_feed::SiteTransport for FeedSite {
    fn get(
        &self,
        request: &dex_connectors_sdk::providerhttp::ProviderHttpRequest,
    ) -> std::io::Result<dex_connector_superdurable_web_feed::SiteResponse> {
        use std::sync::atomic::Ordering;
        assert_eq!(request.url, "https://example.com/feed");
        Ok(dex_connector_superdurable_web_feed::SiteResponse{
            status:if self.0.fetch_add(1,Ordering::SeqCst)==0{503}else{200},
            headers:std::collections::HashMap::from([("Content-Type".into(),"application/rss+xml".into())]),
            body:Box::new(std::io::Cursor::new(b"<rss><channel><title>Engineering</title><item><guid>post-42</guid></item></channel></rss>"))
        })
    }
}

#[test]
fn retries_and_returns_feed() -> Result<(), Box<dyn Error>> {
    let site = Arc::new(FeedSite(std::sync::atomic::AtomicUsize::new(0)));
    let client = Arc::new(Client::with_transport(
        Default::default(),
        site.clone(),
        std::time::SystemTime::now,
    )?);
    let feed: Feed = support::read_once(
        || ReadFeedFlow::new(client.read_feed()),
        FeedRequest {
            url: "https://example.com/feed".into(),
            limit: 2,
        },
    )?;
    assert_eq!(site.0.load(std::sync::atomic::Ordering::SeqCst), 2);
    assert_eq!(feed.title, "Engineering");
    assert_eq!(feed.items[0].id, "post-42");
    Ok(())
}
