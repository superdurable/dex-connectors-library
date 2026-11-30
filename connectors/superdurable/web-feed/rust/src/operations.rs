// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    fetch::{self, Document, ReadError},
    *,
};
use dex_connectors_sdk::{
    Call, Failure, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use std::sync::Arc;

fn limit(value: i64, default: usize, max: usize) -> Result<usize, ReadError> {
    if value == 0 {
        return Ok(default);
    }
    usize::try_from(value)
        .ok()
        .filter(|n| *n <= max)
        .ok_or_else(|| ReadError::defect("The requested limit is outside its permitted range"))
}
fn read_feed(client: &Client, input: &ReadFeedInput) -> Result<(Document, Feed), ReadError> {
    let entries = limit(input.limit, 50, 200)?;
    let characters = limit(input.max_summary_characters, 500, 4000)?;
    let doc = fetch::fetch(
        client,
        &input.url,
        fetch::FEED,
        &input.etag,
        &input.last_modified,
        (client.clock)(),
    )?;
    let mut out = if doc.status == 304 {
        Feed::default()
    } else {
        feeds::parse(&doc, entries, characters)?
    };
    out.etag = doc.etag.clone();
    out.last_modified = doc.modified.clone();
    Ok((doc, out))
}
fn read_sitemap(
    client: &Client,
    input: &ReadSitemapInput,
) -> Result<(Document, Sitemap), ReadError> {
    let entries = limit(input.limit, 200, 2000)?;
    if !input.path_prefix.is_empty() && !input.path_prefix.starts_with('/')
        || input.path_prefix.contains(['?', '#'])
        || input.path_prefix.len() > 512
    {
        return Err(ReadError::defect("Invalid sitemap path prefix"));
    }
    if let Some(after) = &input.last_modified_after
        && chrono::DateTime::parse_from_rfc3339(after).is_err()
    {
        return Err(ReadError::defect("Invalid lastModifiedAfter timestamp"));
    }
    let doc = fetch::fetch(
        client,
        &input.url,
        fetch::SITEMAP,
        &input.etag,
        &input.last_modified,
        (client.clock)(),
    )?;
    let mut out = if doc.status == 304 {
        Sitemap::default()
    } else {
        sitemap::parse(&doc, input, entries)?
    };
    out.etag = doc.etag.clone();
    out.last_modified = doc.modified.clone();
    Ok((doc, out))
}
fn discover_feeds(
    client: &Client,
    input: &DiscoverFeedsInput,
) -> Result<(Document, DiscoveredFeeds), ReadError> {
    let doc = fetch::fetch(client, &input.url, fetch::HEAD, "", "", (client.clock)())?;
    let out = html::discover(&doc);
    Ok((doc, out))
}
fn read_page_metadata(
    client: &Client,
    input: &ReadPageMetadataInput,
) -> Result<(Document, PageMetadata), ReadError> {
    let doc = fetch::fetch(client, &input.url, fetch::HEAD, "", "", (client.clock)())?;
    let out = html::metadata(&doc);
    Ok((doc, out))
}
fn read_page(client: &Client, input: &ReadPageInput) -> Result<(Document, Page), ReadError> {
    let count = limit(input.max_text_characters, 20000, 100000)?;
    let doc = fetch::fetch(
        client,
        &input.url,
        fetch::PAGE,
        &input.etag,
        &input.last_modified,
        (client.clock)(),
    )?;
    let mut out = if doc.status == 304 {
        Page::default()
    } else {
        html::page(&doc, count)
    };
    out.status_code = i64::from(doc.status);
    out.etag = doc.etag.clone();
    out.last_modified = doc.modified.clone();
    Ok((doc, out))
}

macro_rules! reader {
    ($id:ident,$operation:ident,$input:ty,$output:ty,$read:ident,$factory:ident,$branch:literal,$doc:literal)=>{
        #[doc=$doc]
        #[derive(Clone)]
        pub struct $operation{client:Arc<Client>}
        impl Client{
            #[doc=$doc]
            pub fn $read(self:&Arc<Self>)->$operation{$operation{client:Arc::clone(self)}}
        }
        impl Query for $operation{
            type Input=$input;type Output=$output;
            fn definition(&self)->QueryDefinition{generated_definitions::$id::definition()}
            fn invoke(&self,_:&Call<'_>,input:&Self::Input)->QueryAttempt<Self::Output>{
                match $read(&self.client,input){
                    Ok((doc,mut out))=>{out.final_url=doc.url.to_string();out.fetched_at=document::stamp((self.client.clock)().into());
                        QueryAttempt::branch(if doc.status==304{"notModified"}else{$branch},out,Receipt::default(),None)}
                    Err(error)=>{let failure=Failure::new(error.kind,"web-feed",self.definition().operation.operation_id,error.message);if error.branch=="retry"{QueryAttempt::retry(failure,error.delay)}else{QueryAttempt::branch(error.branch,<$output>::default(),Receipt::default(),Some(failure))}}
                }
            }
        }
        #[doc=concat!("Build a named ",stringify!($id)," Query Step with its declared branch targets.")]
        pub fn $factory<I>(config:QueryStepConfig<I,$operation>)->Result<QueryStep<I,$operation>,ValidationError>{
            if config.connection.provider!="web-feed"{return Err(ValidationError::new("Web Feeds connection provider differs"));}QueryStep::new(config)
        }
    }
}
reader!(
    ReadFeed,
    ReadFeedOperation,
    ReadFeedInput,
    Feed,
    read_feed,
    new_read_feed_step,
    "read",
    "Read bounded entries from a public RSS, RDF, Atom or JSON feed."
);
reader!(
    ReadSitemap,
    ReadSitemapOperation,
    ReadSitemapInput,
    Sitemap,
    read_sitemap,
    new_read_sitemap_step,
    "read",
    "Read and filter a single public sitemap."
);
reader!(
    ReadPage,
    ReadPageOperation,
    ReadPageInput,
    Page,
    read_page,
    new_read_page_step,
    "read",
    "Read the visible text of an HTML or plain-text page."
);
reader!(
    ReadPageMetadata,
    ReadPageMetadataOperation,
    ReadPageMetadataInput,
    PageMetadata,
    read_page_metadata,
    new_read_page_metadata_step,
    "read",
    "Extract page metadata from a bounded HTML prefix."
);
reader!(
    DiscoverFeeds,
    DiscoverFeedsOperation,
    DiscoverFeedsInput,
    DiscoveredFeeds,
    discover_feeds,
    new_discover_feeds_step,
    "discovered",
    "Find advertised feed links in a public HTML page."
);
