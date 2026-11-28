// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_mongodb::Client;
use mongodb::bson::{Document, doc, oid::ObjectId};
use std::{error::Error, sync::Arc};

pub struct CollectionFixture {
    uri: String,
    pub collection: String,
    settings: tempfile::NamedTempFile,
}
impl CollectionFixture {
    pub fn new() -> Result<Self, Box<dyn Error>> {
        let fixture = Self {
            settings: tempfile::NamedTempFile::new()?,
            uri: std::env::var("MONGODB_CONNECTOR_TEST_URI")?,
            collection: format!("rs_{}", ObjectId::new().to_hex()),
        };
        fixture.with_collection(true)?;
        Ok(fixture)
    }
    pub fn client(&self) -> Result<Arc<Client>, Box<dyn Error>> {
        use dex_connectors_sdk::projectconfig::load_dex_web_project;
        use std::io::Write;

        let settings = serde_json::json!({"schemaVersion":"connectors.dex.dev/local-connections/v1alpha1","connections":[{
            "connectorId":"mongodb","provider":"mongodb","connectionName":"mongodb",
            "modulePath":"github.com/superdurable/dex-connectors-library/connectors/mongodb/go",
            "configuration":{"database":"connector_test","timeout":0,"maxDocuments":0,"maxResponseBytes":0},"credentials":{"connection_uri":self.uri}
        }]});
        self.settings
            .as_file()
            .write_all(&serde_json::to_vec(&settings)?)?;
        self.settings.as_file().flush()?;
        let project = load_dex_web_project(self.settings.path())?;
        Ok(Arc::new(Client::from_project(&project, "mongodb")?))
    }
    pub fn drop_collection(&self) -> Result<(), Box<dyn Error>> {
        self.with_collection(false)
    }
    fn with_collection(&self, seed: bool) -> Result<(), Box<dyn Error>> {
        tokio::runtime::Builder::new_current_thread()
            .enable_all()
            .build()?
            .block_on(async {
                let driver = mongodb::Client::with_uri_str(&self.uri).await?;
                let collection = driver
                    .database("connector_test")
                    .collection::<Document>(&self.collection);
                if seed {
                    collection
                        .insert_many([
                            doc! {"status":"active"},
                            doc! {"status":"active"},
                            doc! {"status":"other"},
                        ])
                        .await?;
                } else {
                    collection.drop().await?;
                }
                driver.shutdown().await;
                Ok(())
            })
    }
}
