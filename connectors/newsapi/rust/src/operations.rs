// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    ArticlePage, Client, GetTopHeadlinesInput, ListSourcesInput, SearchArticlesInput, SourcesPage,
    filters, generated_definitions as definitions, pages,
};
use dex_connectors_sdk::{
    self as sdk, Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep,
    QueryStepConfig, Receipt, ValidationError,
};
use sdk::providerhttp::{self, ProviderHttpError, ProviderHttpResponse};
use std::{sync::Arc, time::SystemTime};

/// Search articles matching a keyword.
pub struct SearchArticlesOperation(pub(crate) Arc<Client>);
impl Query for SearchArticlesOperation {
    type Input = SearchArticlesInput;
    type Output = ArticlePage;
    fn definition(&self) -> QueryDefinition {
        definitions::SearchArticles::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &SearchArticlesInput) -> QueryAttempt<ArticlePage> {
        self.0.read(
            call,
            "searchArticles",
            filters::search(input),
            "searched",
            |body| {
                pages::articles(
                    body,
                    input.page,
                    if input.page_size == 0 {
                        100
                    } else {
                        input.page_size
                    },
                )
            },
        )
    }
}
/// Bind the searchArticles Query to its named NewsAPI connection and branch targets.
pub fn new_search_articles_step<Input>(
    config: QueryStepConfig<Input, SearchArticlesOperation>,
) -> Result<QueryStep<Input, SearchArticlesOperation>, ValidationError> {
    if config.connection.provider != "newsapi" {
        return Err(ValidationError::new("NewsAPI connection provider differs"));
    }
    QueryStep::new(config)
}
/// Fetch current headlines for a country.
pub struct GetTopHeadlinesOperation(pub(crate) Arc<Client>);
impl Query for GetTopHeadlinesOperation {
    type Input = GetTopHeadlinesInput;
    type Output = ArticlePage;
    fn definition(&self) -> QueryDefinition {
        definitions::GetTopHeadlines::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &GetTopHeadlinesInput) -> QueryAttempt<ArticlePage> {
        self.0.read(
            call,
            "getTopHeadlines",
            filters::headlines(input),
            "found",
            |body| {
                pages::articles(
                    body,
                    input.page,
                    if input.page_size == 0 {
                        20
                    } else {
                        input.page_size
                    },
                )
            },
        )
    }
}
/// Bind the getTopHeadlines Query to its named NewsAPI connection and branch targets.
pub fn new_get_top_headlines_step<Input>(
    config: QueryStepConfig<Input, GetTopHeadlinesOperation>,
) -> Result<QueryStep<Input, GetTopHeadlinesOperation>, ValidationError> {
    if config.connection.provider != "newsapi" {
        return Err(ValidationError::new("NewsAPI connection provider differs"));
    }
    QueryStep::new(config)
}
/// List publishers in a language.
pub struct ListSourcesOperation(pub(crate) Arc<Client>);
impl Query for ListSourcesOperation {
    type Input = ListSourcesInput;
    type Output = SourcesPage;
    fn definition(&self) -> QueryDefinition {
        definitions::ListSources::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &ListSourcesInput) -> QueryAttempt<SourcesPage> {
        self.0.read(
            call,
            "listSources",
            filters::sources(input),
            "listed",
            pages::sources,
        )
    }
}
/// Bind the listSources Query to its named NewsAPI connection and branch targets.
pub fn new_list_sources_step<Input>(
    config: QueryStepConfig<Input, ListSourcesOperation>,
) -> Result<QueryStep<Input, ListSourcesOperation>, ValidationError> {
    if config.connection.provider != "newsapi" {
        return Err(ValidationError::new("NewsAPI connection provider differs"));
    }
    QueryStep::new(config)
}
impl Client {
    fn read<T: Default>(
        &self,
        call: &Call<'_>,
        operation: &str,
        path: Option<String>,
        happy: &str,
        decode: impl FnOnce(&[u8]) -> Option<T>,
    ) -> QueryAttempt<T> {
        let branch = |name, kind, message| {
            QueryAttempt::branch(
                name,
                T::default(),
                Receipt::default(),
                Some(Failure::new(kind, "newsapi", operation, message)),
            )
        };
        let retry = |kind, message, delay| {
            QueryAttempt::retry(Failure::new(kind, "newsapi", operation, message), delay)
        };
        let Some(path) = path else {
            return branch("defect", FailureKind::Validation, "Invalid NewsAPI filters");
        };
        let mut response = match self.send(call, &path) {
            Ok(response) => response,
            Err(FailureKind::Authentication) => {
                return branch(
                    "defect",
                    FailureKind::Authentication,
                    "NewsAPI credentials unavailable",
                );
            }
            Err(kind) => return retry(kind, "NewsAPI request failed", 0.0),
        };
        let status = response.status();
        if status != 200 {
            let code = provider_error_code(&mut response);
            let delay = providerhttp::parse_retry_after(
                response.headers().get("Retry-After").unwrap_or(""),
                SystemTime::now(),
            );
            let kind = match (status, code.as_str()) {
                (_, "apiKeyExhausted") => FailureKind::QuotaExhausted,
                (429, _) => {
                    return retry(
                        FailureKind::RateLimit,
                        "NewsAPI rate limited the request",
                        delay,
                    );
                }
                (408 | 500.., _) => {
                    return retry(
                        FailureKind::Availability,
                        "NewsAPI temporarily unavailable",
                        delay,
                    );
                }
                (401, _) | (_, "apiKeyDisabled" | "apiKeyInvalid" | "apiKeyMissing") => {
                    FailureKind::Authentication
                }
                (426, _) => FailureKind::Authorization,
                (
                    _,
                    "parameterInvalid" | "parametersMissing" | "sourcesTooMany"
                    | "sourceDoesNotExist",
                ) => FailureKind::Validation,
                _ => FailureKind::ProviderRejection,
            };
            return branch("providerRejected", kind, "NewsAPI rejected the request");
        }
        match providerhttp::read_bounded_body(&mut response, self.max_response_bytes) {
            Ok(body) => match decode(&body) {
                Some(value) => QueryAttempt::branch(happy, value, Receipt::default(), None),
                None => branch(
                    "invalidResponse",
                    FailureKind::Protocol,
                    "Malformed NewsAPI response",
                ),
            },
            Err(ProviderHttpError::BodyTooLarge(_)) => branch(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "NewsAPI response exceeded limit",
            ),
            Err(_) => retry(
                FailureKind::Availability,
                "NewsAPI response interrupted",
                0.0,
            ),
        }
    }
}
fn provider_error_code(response: &mut ProviderHttpResponse) -> String {
    let Ok(body) = providerhttp::read_bounded_body(response, providerhttp::MAX_ERROR_BODY_BYTES)
    else {
        return String::new();
    };
    providerhttp::read_error_tokens(&body, &["/code"])
        .into_iter()
        .next()
        .unwrap_or_default()
}
