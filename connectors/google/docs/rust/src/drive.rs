// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    document::{null_default, valid_id},
    edit::valid_text,
};
use dex_connectors_sdk::Rfc3339NanoTimestamp;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::collections::BTreeMap;

const DOC_MIME: &str = "application/vnd.google-apps.document";
const FILE_FIELDS: &str = "id,name,mimeType,parents,webViewLink,createdTime,trashed";
const JSON_TYPE: &str = "application/json; charset=UTF-8";

/// Create a Google document in the connected account's Drive.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateDocumentInput {
    /// Nonblank single-line title, up to 1024 UTF-8 bytes.
    pub title: String,
    /// Destination folder ID. Blank selects the My Drive root.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub parent_folder_id: String,
    /// Initial content. Blank creates a document without an upload.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub initial_text: String,
    /// Import format, plainText by default or markdown.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub initial_text_format: String,
}
impl CreateDocumentInput {
    pub(super) fn validate(&self, limit: usize) -> bool {
        !self.title.trim().is_empty()
            && !self.title.contains(['\n', '\u{b}'])
            && valid_text(&self.title, 1024)
            && (self.parent_folder_id.is_empty() || valid_id(&self.parent_folder_id, false))
            && matches!(
                self.initial_text_format.as_str(),
                "" | "plainText" | "markdown"
            )
            && valid_text(&self.initial_text, limit)
    }
}

/// Result of creating or recovering a Google document.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreateDocumentOutput {
    /// Drive metadata for the confirmed document.
    pub document: CreatedDocument,
    /// True when an earlier attempt created the document.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_from_earlier_attempt: bool,
}

/// Selected Google Drive file metadata.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct CreatedDocument {
    /// Google Docs document ID, also used as its Drive file ID.
    pub document_id: String,
    /// Title returned by Drive.
    pub title: String,
    /// Parent folder IDs, when supplied.
    #[serde(skip_serializing_if = "Vec::is_empty")]
    pub parents: Vec<String>,
    /// Browser URL returned by Drive.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub web_view_link: String,
    /// Provider creation time at nanosecond precision.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created_time: Option<Rfc3339NanoTimestamp>,
    /// True if the document has been moved to trash.
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub is_trashed: bool,
}

pub(super) struct Upload {
    pub path: String,
    pub content_type: String,
    pub body: Vec<u8>,
}
impl Upload {
    pub fn encode(input: &CreateDocumentInput, key: &str) -> Self {
        let mut meta = BTreeMap::from([
            ("appProperties", json!({"dexIdempotencyKey":key})),
            ("mimeType", json!(DOC_MIME)),
            ("name", json!(input.title)),
        ]);
        if !input.parent_folder_id.is_empty() {
            meta.insert("parents", json!([input.parent_folder_id]));
        }
        let metadata = serde_json::to_string(&meta)
            .expect("serializable metadata")
            .replace('&', "\\u0026")
            .replace('<', "\\u003c")
            .replace('>', "\\u003e")
            .replace('\u{2028}', "\\u2028")
            .replace('\u{2029}', "\\u2029");
        let mut query = form_urlencoded::Serializer::new(String::new());
        query
            .append_pair("fields", FILE_FIELDS)
            .append_pair("supportsAllDrives", "true");
        if input.initial_text.is_empty() {
            return Self {
                path: format!("/drive/v3/files?{}", query.finish()),
                content_type: JSON_TYPE.into(),
                body: metadata.into_bytes(),
            };
        }
        let boundary = uuid::Uuid::new_v4().to_string();
        let media = if input.initial_text_format == "markdown" {
            "text/markdown"
        } else {
            "text/plain"
        };
        let body = format!(
            "--{boundary}\r\nContent-Type: {JSON_TYPE}\r\n\r\n{metadata}\r\n--{boundary}\r\nContent-Type: {media}; charset=UTF-8\r\n\r\n{}\r\n--{boundary}--\r\n",
            input.initial_text
        );
        query.append_pair("uploadType", "multipart");
        Self {
            path: format!("/upload/drive/v3/files?{}", query.finish()),
            content_type: format!("multipart/related; boundary={boundary}"),
            body: body.into_bytes(),
        }
    }
}

pub(super) fn file_path(id: &str) -> String {
    let query = form_urlencoded::Serializer::new(String::new())
        .append_pair("fields", FILE_FIELDS)
        .append_pair("supportsAllDrives", "true")
        .finish();
    format!("/drive/v3/files/{id}?{query}")
}
pub(super) fn lookup_path(key: &str) -> String {
    let escaped = key.replace('\\', "\\\\").replace('\'', "\\'");
    let query = form_urlencoded::Serializer::new(String::new())
        .append_pair("corpora", "allDrives")
        .append_pair("fields", &format!("incompleteSearch,files({FILE_FIELDS})"))
        .append_pair("includeItemsFromAllDrives", "true")
        .append_pair("pageSize", "10")
        .append_pair(
            "q",
            &format!("appProperties has {{ key='dexIdempotencyKey' and value='{escaped}' }}"),
        )
        .append_pair("spaces", "drive")
        .append_pair("supportsAllDrives", "true")
        .finish();
    format!("/drive/v3/files?{query}")
}

#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
struct DriveFile {
    #[serde(deserialize_with = "null_default")]
    id: String,
    #[serde(deserialize_with = "null_default")]
    name: String,
    #[serde(deserialize_with = "null_default")]
    mime_type: String,
    #[serde(deserialize_with = "null_default")]
    parents: Vec<String>,
    #[serde(deserialize_with = "null_default")]
    web_view_link: String,
    created_time: Option<Rfc3339NanoTimestamp>,
    #[serde(deserialize_with = "null_default")]
    trashed: bool,
}
impl DriveFile {
    fn document(self) -> Result<CreatedDocument, ()> {
        if !valid_id(&self.id, false) || self.mime_type != DOC_MIME {
            return Err(());
        }
        Ok(CreatedDocument {
            document_id: self.id,
            title: self.name,
            parents: self.parents,
            web_view_link: self.web_view_link,
            created_time: self.created_time.filter(|t| !t.is_zero()),
            is_trashed: self.trashed,
        })
    }
}
pub(super) fn document(bytes: &[u8]) -> Result<CreatedDocument, ()> {
    serde_json::from_slice::<DriveFile>(bytes)
        .map_err(|_| ())?
        .document()
}
pub(super) fn accepted_id(bytes: Option<&[u8]>) -> Option<String> {
    let object: serde_json::Map<String, Value> = serde_json::from_slice(bytes?).ok()?;
    object
        .get("id")?
        .as_str()
        .filter(|id| valid_id(id, false))
        .map(str::to_owned)
}
pub(super) struct Lookup {
    pub earliest: Option<CreatedDocument>,
    pub incomplete: bool,
}
impl Lookup {
    pub fn decode(bytes: &[u8]) -> Result<Self, ()> {
        #[derive(Deserialize, Default)]
        #[serde(default, rename_all = "camelCase")]
        struct Page {
            #[serde(deserialize_with = "null_default")]
            files: Vec<DriveFile>,
            #[serde(deserialize_with = "null_default")]
            incomplete_search: bool,
        }
        let object: serde_json::Map<String, Value> =
            serde_json::from_slice(bytes).map_err(|_| ())?;
        let page: Page = serde_json::from_value(Value::Object(object)).map_err(|_| ())?;
        let mut earliest = None;
        let time = |file: &CreatedDocument| {
            file.created_time.as_ref().map_or_else(
                || Rfc3339NanoTimestamp::zero().unix_nanoseconds(),
                |t| t.unix_nanoseconds(),
            )
        };
        for file in page.files {
            let doc = file.document()?;
            if earliest
                .as_ref()
                .is_none_or(|prior| time(&doc) < time(prior))
            {
                earliest = Some(doc);
            }
        }
        Ok(Self {
            earliest,
            incomplete: page.incomplete_search,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use base64::{Engine, engine::general_purpose::STANDARD};

    fn assert_target(path: &str, exchange: &Value) {
        let (endpoint, query) = path.split_once('?').unwrap();
        assert_eq!(endpoint, exchange["path"]);
        let mut actual = BTreeMap::<String, Vec<String>>::new();
        for (name, value) in form_urlencoded::parse(query.as_bytes()) {
            actual
                .entry(name.into_owned())
                .or_default()
                .push(value.into_owned());
        }
        assert_eq!(json!(actual), exchange["query"]);
    }

    #[test]
    fn create_request_and_document_match_go_recording() {
        let recordings: Value =
            serde_json::from_str(include_str!("../tests/support/scenarios.json")).unwrap();
        let scenario = recordings["scenarios"]
            .as_array()
            .unwrap()
            .iter()
            .find(|case| case["name"] == "create_created")
            .unwrap();
        let input: CreateDocumentInput = serde_json::from_value(scenario["input"].clone()).unwrap();
        assert!(input.validate(1024));
        let key = scenario["idempotencyKey"].as_str().unwrap();
        assert_target(&lookup_path(key), &scenario["exchanges"][0]);
        let exchange = &scenario["exchanges"][1];
        let upload = Upload::encode(&input, key);
        assert_target(&upload.path, exchange);
        let boundary = upload
            .content_type
            .strip_prefix("multipart/related; boundary=")
            .unwrap();
        let mut expected = Vec::new();
        for part in exchange["requestBody"]["$multipart"].as_array().unwrap() {
            let media_type = part["headers"]["Content-Type"][0].as_str().unwrap();
            expected.extend(format!("--{boundary}\r\nContent-Type: {media_type}\r\n\r\n").bytes());
            expected.extend(
                STANDARD
                    .decode(part["bodyBase64"].as_str().unwrap())
                    .unwrap(),
            );
            expected.extend(b"\r\n");
        }
        expected.extend(format!("--{boundary}--\r\n").bytes());
        assert_eq!(expected, upload.body);
        let reply = exchange["body"].as_str().unwrap().as_bytes();
        assert_eq!(
            json!(document(reply).unwrap()),
            scenario["expected"]["output"]["document"]
        );
    }

    #[test]
    fn reconcile_earliest_document_including_trash() {
        let file = |id: &str, time: &str, trashed: bool| json!({"id":id,"mimeType":DOC_MIME,"createdTime":time,"trashed":trashed});
        let page = json!({"incompleteSearch":true,"files":[file("later","2026-10-01T09:00:00.000000002Z",false),file("earlier","2026-10-01T10:00:00.000000001+01:00",true)]});
        let lookup = Lookup::decode(&serde_json::to_vec(&page).unwrap()).unwrap();
        assert!(lookup.incomplete);
        let recovered = lookup.earliest.unwrap();
        assert_eq!(recovered.document_id, "earlier");
        assert!(recovered.is_trashed);
        let partial = br#"{"id":"known"}"#;
        assert!(document(partial).is_err());
        assert_eq!(accepted_id(Some(partial)).as_deref(), Some("known"));
        assert!(file_path("known").starts_with("/drive/v3/files/known?"));
        assert!(Lookup::decode(br#"{"files":[{}]}"#).is_err());
    }
}
