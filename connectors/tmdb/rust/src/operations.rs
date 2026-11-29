// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use super::{Client, generated_definitions, models::*, provider_fields::ProviderFields};
use dex_connectors_sdk::{
    Call, Failure, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig,
    Receipt, ValidationError, providerhttp,
};
use std::{sync::Arc, time::SystemTime};

/// TMDB searchMovies query with a call-time credential source.
pub struct SearchMoviesOperation(pub(crate) Arc<Client>);
impl Query for SearchMoviesOperation {
    type Input = SearchMoviesInput;
    type Output = MoviePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchMovies::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "searchMovies",
            false,
            search_path("movie", &input.query, input.page),
            |wire| {
                Some(MoviePage {
                    page: page_number(wire)?,
                    total_pages: integer(wire, "total_pages")?,
                    total_results: integer(wire, "total_results")?,
                    results: records(wire, decode_movie)?,
                })
            },
        )
    }
}

/// Bind the searchMovies Step to a TMDB connection and its declared branches.
pub fn new_search_movies_step<I>(
    config: QueryStepConfig<I, SearchMoviesOperation>,
) -> Result<QueryStep<I, SearchMoviesOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

/// TMDB getMovie query with a call-time credential source.
pub struct GetMovieOperation(pub(crate) Arc<Client>);
impl Query for GetMovieOperation {
    type Input = GetMovieInput;
    type Output = Movie;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetMovie::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "getMovie",
            true,
            (input.id > 0).then(|| format!("/movie/{}", input.id)),
            |wire| {
                let record = decode_movie(wire)?;
                (record.id == input.id).then_some(record)
            },
        )
    }
}

/// Bind the getMovie Step to a TMDB connection and its declared branches.
pub fn new_get_movie_step<I>(
    config: QueryStepConfig<I, GetMovieOperation>,
) -> Result<QueryStep<I, GetMovieOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

/// TMDB searchTV query with a call-time credential source.
pub struct SearchTVOperation(pub(crate) Arc<Client>);
impl Query for SearchTVOperation {
    type Input = SearchTVInput;
    type Output = TVPage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchTV::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "searchTV",
            false,
            search_path("tv", &input.query, input.page),
            |wire| {
                Some(TVPage {
                    page: page_number(wire)?,
                    total_pages: integer(wire, "total_pages")?,
                    total_results: integer(wire, "total_results")?,
                    results: records(wire, decode_tv_series)?,
                })
            },
        )
    }
}

/// Bind the searchTV Step to a TMDB connection and its declared branches.
pub fn new_search_tv_step<I>(
    config: QueryStepConfig<I, SearchTVOperation>,
) -> Result<QueryStep<I, SearchTVOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

/// TMDB getTV query with a call-time credential source.
pub struct GetTVOperation(pub(crate) Arc<Client>);
impl Query for GetTVOperation {
    type Input = GetTVInput;
    type Output = TVSeries;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetTV::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "getTV",
            true,
            (input.id > 0).then(|| format!("/tv/{}", input.id)),
            |wire| {
                let record = decode_tv_series(wire)?;
                (record.id == input.id).then_some(record)
            },
        )
    }
}

/// Bind the getTV Step to a TMDB connection and its declared branches.
pub fn new_get_tv_step<I>(
    config: QueryStepConfig<I, GetTVOperation>,
) -> Result<QueryStep<I, GetTVOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

/// TMDB searchPeople query with a call-time credential source.
pub struct SearchPeopleOperation(pub(crate) Arc<Client>);
impl Query for SearchPeopleOperation {
    type Input = SearchPeopleInput;
    type Output = PeoplePage;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::SearchPeople::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "searchPeople",
            false,
            search_path("person", &input.query, input.page),
            |wire| {
                Some(PeoplePage {
                    page: page_number(wire)?,
                    total_pages: integer(wire, "total_pages")?,
                    total_results: integer(wire, "total_results")?,
                    results: records(wire, decode_person)?,
                })
            },
        )
    }
}

/// Bind the searchPeople Step to a TMDB connection and its declared branches.
pub fn new_search_people_step<I>(
    config: QueryStepConfig<I, SearchPeopleOperation>,
) -> Result<QueryStep<I, SearchPeopleOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

/// TMDB getPerson query with a call-time credential source.
pub struct GetPersonOperation(pub(crate) Arc<Client>);
impl Query for GetPersonOperation {
    type Input = GetPersonInput;
    type Output = Person;
    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetPerson::definition()
    }
    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        run_query(
            &self.0,
            call,
            "getPerson",
            true,
            (input.id > 0).then(|| format!("/person/{}", input.id)),
            |wire| {
                let record = decode_person(wire)?;
                (record.id == input.id).then_some(record)
            },
        )
    }
}

/// Bind the getPerson Step to a TMDB connection and its declared branches.
pub fn new_get_person_step<I>(
    config: QueryStepConfig<I, GetPersonOperation>,
) -> Result<QueryStep<I, GetPersonOperation>, ValidationError> {
    if config.connection.provider != "tmdb" {
        return Err(ValidationError::new("TMDB connection provider differs"));
    }
    QueryStep::new(config)
}

fn search_path(resource: &str, query: &str, page: i64) -> Option<String> {
    if query.trim().is_empty() || !(0..=500).contains(&page) {
        return None;
    }
    let mut params = form_urlencoded::Serializer::new(String::new());
    if page > 0 {
        params.append_pair("page", &page.to_string());
    }
    let encoded = params
        .append_pair("query", query)
        .finish()
        .replace('*', "%2A")
        .replace("%7E", "~");
    Some(format!("/search/{resource}?{encoded}"))
}
fn run_query<O: Default>(
    client: &Client,
    call: &Call<'_>,
    operation: &str,
    lookup: bool,
    path: Option<String>,
    decode: impl FnOnce(&ProviderFields) -> Option<O>,
) -> QueryAttempt<O> {
    let failure = |kind, message| Failure::new(kind, "tmdb", operation, message);
    let failed = |branch, kind, message| {
        QueryAttempt::branch(
            branch,
            O::default(),
            Receipt::default(),
            Some(failure(kind, message)),
        )
    };
    let retry = |kind, delay| QueryAttempt::retry(failure(kind, "TMDB request failed"), delay);
    let Some(path) = path else {
        return failed(
            "defect",
            FailureKind::Validation,
            "Invalid TMDB query input",
        );
    };
    let key = match client.resolve_key(call) {
        Ok(key) => key,
        Err(kind) => return failed("defect", kind, "TMDB credentials unavailable"),
    };
    let mut response = match client.send(&key, &path) {
        Ok(r) => r,
        Err(kind) => return retry(kind, 0.0),
    };
    let status = response.status();
    let delay = providerhttp::parse_retry_after(
        response.headers().get("Retry-After").unwrap_or(""),
        SystemTime::now(),
    );
    match status {
        429 => return retry(FailureKind::RateLimit, delay),
        408 | 500.. => return retry(FailureKind::Availability, delay),
        404 if lookup => return failed("notFound", FailureKind::NotFound, "TMDB record not found"),
        200 => {}
        _ => {
            return failed(
                "providerRejected",
                FailureKind::ProviderRejection,
                "TMDB rejected the request",
            );
        }
    }
    let body = match providerhttp::read_bounded_body(&mut response, client.max_response_bytes) {
        Ok(b) => b,
        Err(providerhttp::ProviderHttpError::BodyTooLarge(_)) => {
            return failed(
                "invalidResponse",
                FailureKind::ResponseTooLarge,
                "TMDB response exceeded the configured limit",
            );
        }
        Err(_) => return retry(FailureKind::Availability, 0.0),
    };
    let output = serde_json::from_str::<ProviderFields>(&String::from_utf8_lossy(&body))
        .ok()
        .and_then(|fields| decode(&fields));
    match output {
        Some(record) => QueryAttempt::branch(
            if lookup { "found" } else { "searched" },
            record,
            Receipt::default(),
            None,
        ),
        None => failed(
            "invalidResponse",
            FailureKind::Protocol,
            "Invalid TMDB response",
        ),
    }
}

fn integer(fields: &ProviderFields, key: &str) -> Option<i64> {
    match fields.0.get(key).map(|raw| raw.get()) {
        None | Some("null") => Some(0),
        Some(token) => token.parse::<i64>().ok(),
    }
}
fn text(fields: &ProviderFields, key: &str) -> Option<String> {
    Some(
        serde_json::from_str::<Option<String>>(fields.0.get(key).map_or("null", |v| v.get()))
            .ok()?
            .unwrap_or_default(),
    )
}
fn page_number(fields: &ProviderFields) -> Option<i64> {
    let page = integer(fields, "page")?;
    (page > 0).then_some(page)
}
fn records<T: Default>(
    fields: &ProviderFields,
    decode: impl Fn(&ProviderFields) -> Option<T>,
) -> Option<Vec<T>> {
    let items =
        serde_json::from_str::<Vec<Option<ProviderFields>>>(fields.0.get("results")?.get()).ok()?;
    items
        .into_iter()
        .map(|item| match item {
            Some(item) => decode(&item),
            None => Some(T::default()),
        })
        .collect()
}

fn decode_movie(wire: &ProviderFields) -> Option<Movie> {
    Some(Movie {
        id: integer(wire, "id")?,
        title: text(wire, "title")?,
        overview: text(wire, "overview")?,
        release_date: text(wire, "release_date")?,
    })
}
fn decode_tv_series(wire: &ProviderFields) -> Option<TVSeries> {
    Some(TVSeries {
        id: integer(wire, "id")?,
        name: text(wire, "name")?,
        overview: text(wire, "overview")?,
        first_air_date: text(wire, "first_air_date")?,
    })
}
fn decode_person(wire: &ProviderFields) -> Option<Person> {
    Some(Person {
        id: integer(wire, "id")?,
        name: text(wire, "name")?,
        known_for_department: text(wire, "known_for_department")?,
        biography: text(wire, "biography")?,
    })
}
