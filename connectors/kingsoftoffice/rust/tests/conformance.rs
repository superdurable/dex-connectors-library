// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_kingsoftoffice::{Client, ListFolderFilesInput as QueryInput};
use std::sync::Arc;
mod connector {
    pub(super) use dex_connector_kingsoftoffice::Credentials;
}
const ORIGIN: &str = "https://openapi.wps.cn";
const CONNECTOR_ID: &str = "kingsoftoffice";
const OPERATION_ID: &str = "listFolderFiles";
#[path = "support/http_query.rs"]
mod http_query;
fn scenario_credentials(name: &str) -> connector::Credentials {
    connector::Credentials {
        app_id: if name == "listFolderFiles-invalid-credentials" {
            "bad id"
        } else {
            "AK123456"
        }
        .into(),
        app_key: dex_connectors_sdk::SecretString::new("sk098765"),
    }
}
#[test]
fn replay_folder_pages() {
    http_query::replay_at_origin(
        "listFolderFiles",
        ORIGIN,
        |name, credentials, http, limit, _| {
            Arc::new(
                Client::with_http_client(
                    ORIGIN,
                    if name == "listFolderFiles-oversize" {
                        5
                    } else {
                        limit
                    },
                    100,
                    false,
                    credentials,
                    http,
                )
                .unwrap(),
            )
            .list_folder_files()
        },
    );
}
