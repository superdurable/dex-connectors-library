// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// Input for the searchMovies query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SearchMoviesInput {
    /// TMDB search expression.
    pub query: String,
    /// One-based page, or zero for the provider default.
    pub page: i64,
}

/// A search results page of Movie values.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct MoviePage {
    /// Returned page number.
    pub page: i64,
    /// Total matching pages.
    pub total_pages: i64,
    /// Total matching records.
    pub total_results: i64,
    /// Ordered matches on this page.
    pub results: Vec<Movie>,
}

/// Input for the getMovie query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetMovieInput {
    /// Positive TMDB identifier.
    pub id: i64,
}

/// Input for the searchTV query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SearchTVInput {
    /// TMDB search expression.
    pub query: String,
    /// One-based page, or zero for the provider default.
    pub page: i64,
}

/// A search results page of TVSeries values.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct TVPage {
    /// Returned page number.
    pub page: i64,
    /// Total matching pages.
    pub total_pages: i64,
    /// Total matching records.
    pub total_results: i64,
    /// Ordered matches on this page.
    pub results: Vec<TVSeries>,
}

/// Input for the getTV query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetTVInput {
    /// Positive TMDB identifier.
    pub id: i64,
}

/// Input for the searchPeople query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct SearchPeopleInput {
    /// TMDB search expression.
    pub query: String,
    /// One-based page, or zero for the provider default.
    pub page: i64,
}

/// A search results page of Person values.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct PeoplePage {
    /// Returned page number.
    pub page: i64,
    /// Total matching pages.
    pub total_pages: i64,
    /// Total matching records.
    pub total_results: i64,
    /// Ordered matches on this page.
    pub results: Vec<Person>,
}

/// Input for the getPerson query.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct GetPersonInput {
    /// Positive TMDB identifier.
    pub id: i64,
}

/// Public TMDB Movie fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Movie {
    /// Stable TMDB resource identifier.
    pub id: i64,
    /// Title.
    pub title: String,
    /// Summary.
    pub overview: String,
    /// Release date.
    pub release_date: String,
}

/// Public TMDB TVSeries fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct TVSeries {
    /// Stable TMDB resource identifier.
    pub id: i64,
    /// Series name.
    pub name: String,
    /// Summary.
    pub overview: String,
    /// First air date.
    pub first_air_date: String,
}

/// Public TMDB Person fields.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Person {
    /// Stable TMDB resource identifier.
    pub id: i64,
    /// Public display name.
    pub name: String,
    /// Primary department.
    pub known_for_department: String,
    /// Public biography.
    pub biography: String,
}
