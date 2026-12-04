// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use dex_connector_taosdata::{Client, Credentials};
use dex_connectors_sdk::{
    Call, CredentialError, CredentialProvider, SecretString, providerhttp::*,
};
use std::{
    error::Error,
    sync::{
        Arc, Mutex,
        atomic::{AtomicUsize, Ordering},
    },
    time::Duration,
};

#[derive(Default)]
pub struct MetadataEndpoint {
    lookups: AtomicUsize,
    urls: Mutex<Vec<String>>,
}
impl MetadataEndpoint {
    pub fn client(self: &Arc<Self>) -> Result<Arc<Client>, Box<dyn Error>> {
        let http = ProviderHttpClient::with_transport(self.clone(), Duration::from_secs(10))?;
        Ok(Arc::new(Client::with_http_client(
            1048576,
            self.clone(),
            http,
        )?))
    }
    pub fn verify(&self) {
        assert_eq!(
            *self.urls.lock().unwrap(),
            [
                "https://gw.us-central-1.gcp.cloud.tdengine.com/rest/sql?token=sample%2Btoken-1",
                "https://gw.us-central-1.gcp.cloud.tdengine.com/rest/sql?token=sample%2Btoken-2"
            ]
        );
    }
}
impl CredentialProvider<Credentials> for MetadataEndpoint {
    fn resolve(&self, _: &Call<'_>) -> Result<Credentials, CredentialError> {
        let id = self.lookups.fetch_add(1, Ordering::SeqCst) + 1;
        Ok(Credentials {
            cloud_url: SecretString::new("https://gw.us-central-1.gcp.cloud.tdengine.com"),
            cloud_token: SecretString::new(format!("sample+token-{id}")),
        })
    }
}
impl ProviderHttpTransport for MetadataEndpoint {
    fn send(
        &self,
        request: &ProviderHttpRequest,
        _: Duration,
    ) -> Result<ProviderHttpResponse, ProviderHttpError> {
        assert_eq!(request.method, "POST");
        assert_eq!(
            request.body,
            b"select name, ntables, status from information_schema.ins_databases;"
        );
        assert_eq!(
            request
                .headers
                .iter()
                .find(|(key, _)| key.eq_ignore_ascii_case("Content-Type"))
                .map(|(_, value)| value.as_str()),
            Some("text/plain")
        );
        let mut urls = self.urls.lock().unwrap();
        urls.push(request.url.clone());
        Ok(ProviderHttpResponse::new(if urls.len()==1{503}else{200},ResponseHeaders::default(),Box::new(std::io::Cursor::new(br#"{"column_meta":[["name"],["ntables"],["status"]],"rows":1,"data":[["analytics",3,"ready"]]}"#))))
    }
}
