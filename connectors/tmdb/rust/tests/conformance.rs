// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_tmdb::Client;
use dex_connectors_sdk::{SecretString, StaticCredentialProvider};
use std::{collections::HashMap, sync::Arc};

#[path = "support/http_query_operations.rs"]
mod http_query_operations;

#[test]
fn replay_go_recordings() {
    http_query_operations::replay("tmdb", "https://api.themoviedb.org", |scenario| {
        let key = if scenario.name == "searchTV-missing-key" {
            ""
        } else {
            "test-secret-token"
        };
        let limit = if scenario.name == "getMovie-oversized" {
            16
        } else {
            2097152
        };
        let credentials = StaticCredentialProvider::new(HashMap::from([(
            scenario.connection.clone(),
            SecretString::new(key),
        )]));
        let client = Arc::new(
            Client::with_http_client(
                "https://api.themoviedb.org/3",
                limit,
                Arc::new(credentials),
                scenario.http.clone(),
            )
            .unwrap(),
        );
        match scenario.operation_id {
            "searchMovies" => scenario.check(client.search_movies()),
            "getMovie" => scenario.check(client.get_movie()),
            "searchTV" => scenario.check(client.search_tv()),
            "getTV" => scenario.check(client.get_tv()),
            "searchPeople" => scenario.check(client.search_people()),
            "getPerson" => scenario.check(client.get_person()),
            operation => panic!("Unexpected operation {operation}"),
        }
    });
}
