// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Amazon Lambda operations for Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod mutations;
mod queries;
mod settings;

pub use mutations::*;
pub use queries::*;
pub use settings::{Config, Credentials};

use aws_sigv4::{
    http_request::{SignableBody, SignableRequest, SigningSettings, sign},
    sign::v4,
};
use dex_connectors_sdk::{
    Call, CredentialProvider, ValidationError,
    providerhttp::{
        self, AddressPolicy, ProviderHttpClient, ProviderHttpError, ProviderHttpRequest,
    },
};
use std::{
    sync::Arc,
    time::{Duration, SystemTime},
};

/// Lambda binding for one configured Region. Credentials are resolved on each attempt.
pub struct Client {
    endpoint: String,
    region: String,
    max_response_bytes: usize,
    credentials: Arc<dyn CredentialProvider<Credentials>>,
    http: ProviderHttpClient,
    clock: fn() -> SystemTime,
}

impl Client {
    /// Construct a client using the SDK's redirect-safe HTTP transport.
    pub fn new(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
    ) -> Result<Self, ValidationError> {
        let endpoint = config.endpoint()?;
        let policy = if endpoint.starts_with("http://") {
            AddressPolicy::PrivateNetworkHttp
        } else {
            AddressPolicy::PublicHttps
        };
        let timeout = if config.timeout.is_zero() {
            Duration::from_secs(15)
        } else {
            config.timeout
        };
        let http = ProviderHttpClient::new(timeout, policy)?;
        Self::with_transport(config, credentials, http, SystemTime::now)
    }

    /// Configure an injected transport and signing clock.
    pub fn with_transport(
        config: Config,
        credentials: Arc<dyn CredentialProvider<Credentials>>,
        http: ProviderHttpClient,
        clock: fn() -> SystemTime,
    ) -> Result<Self, ValidationError> {
        let endpoint = config.endpoint()?;
        let region = config.region().to_owned();
        let max_response_bytes = if config.max_response_bytes == 0 {
            2 << 20
        } else {
            config.max_response_bytes
        };
        Ok(Self {
            endpoint,
            region,
            max_response_bytes,
            credentials,
            http,
            clock,
        })
    }

    /// Bind settings and credentials from a Dex Web project connection.
    pub fn from_project(
        project: &dex_connectors_sdk::projectconfig::LoadedProject,
        name: &str,
    ) -> Result<Self, Box<dyn std::error::Error>> {
        let (config, credentials) = settings::project_connection(project, name)?;
        Ok(Self::new(config, credentials)?)
    }

    /// Bind a read of one Lambda function.
    pub fn get_function(self: &Arc<Self>) -> GetFunctionOperation {
        GetFunctionOperation(self.clone())
    }

    /// Bind a request for one Lambda function page.
    pub fn list_functions(self: &Arc<Self>) -> ListFunctionsOperation {
        ListFunctionsOperation(self.clone())
    }

    /// Replace a function description.
    pub fn update_function_description(self: &Arc<Self>) -> UpdateFunctionDescriptionOperation {
        UpdateFunctionDescriptionOperation(self.clone())
    }

    /// Delete a complete Lambda function.
    pub fn delete_function(self: &Arc<Self>) -> DeleteFunctionOperation {
        DeleteFunctionOperation(self.clone())
    }

    fn send(
        &self,
        call: &Call<'_>,
        method: &str,
        path: &str,
        body: Option<Vec<u8>>,
    ) -> Result<Exchange, DispatchError> {
        let credential = self
            .credentials
            .resolve(call)
            .map_err(|_| DispatchError::Credential)?;
        let [access, secret, session] = credential.values();
        if !providerhttp::is_header_safe_credential(access)
            || !providerhttp::is_header_safe_credential(secret)
            || (!session.is_empty() && !providerhttp::is_header_safe_credential(session))
        {
            return Err(DispatchError::Credential);
        }
        let identity = aws_credential_types::Credentials::new(
            access,
            secret,
            (!session.is_empty()).then(|| session.to_owned()),
            None,
            "dex-lambda",
        )
        .into();
        let now = (self.clock)();
        let params = v4::SigningParams::builder()
            .identity(&identity)
            .region(&self.region)
            .name("lambda")
            .time(now)
            .settings(SigningSettings::default())
            .build()
            .map_err(|_| DispatchError::Request)?;
        let mut request = ProviderHttpRequest::new(method, format!("{}{path}", self.endpoint));
        if let Some(body) = body {
            request = request
                .header("Content-Type", "application/json")
                .body(body);
        }
        let content_length = request.body.len().to_string();
        let mut headers: Vec<_> = request
            .headers
            .iter()
            .map(|(key, value)| (key.as_str(), value.as_str()))
            .collect();
        if !request.body.is_empty() {
            headers.push(("content-length", &content_length));
        }
        let signable = SignableRequest::new(
            method,
            &request.url,
            headers.into_iter(),
            SignableBody::Bytes(&request.body),
        )
        .map_err(|_| DispatchError::Request)?;
        let (instructions, _) = sign(signable, &params.into())
            .map_err(|_| DispatchError::Request)?
            .into_parts();
        for (name, value) in instructions.headers() {
            let name = match name {
                "authorization" => "Authorization",
                "x-amz-date" => "X-Amz-Date",
                "x-amz-security-token" => "X-Amz-Security-Token",
                other => other,
            };
            request = request.header(name, value);
        }
        let mut response = self
            .http
            .send_traced(&request)
            .map_err(|_| DispatchError::Request)?;
        let delay = providerhttp::parse_retry_after(
            response.headers().get("Retry-After").unwrap_or(""),
            now,
        );
        let status = response.status();
        let body = providerhttp::read_bounded_body(&mut response, self.max_response_bytes);
        if body.as_ref().is_ok_and(|bytes| {
            [access, secret, session].iter().any(|value| {
                !value.is_empty()
                    && bytes
                        .windows(value.len())
                        .any(|window| window == value.as_bytes())
            })
        }) {
            return Err(DispatchError::Credential);
        }
        Ok(Exchange {
            status,
            delay,
            body,
            credentials: credential,
        })
    }
}

struct Exchange {
    status: u16,
    delay: f64,
    body: Result<Vec<u8>, ProviderHttpError>,
    credentials: Credentials,
}

enum DispatchError {
    Credential,
    Request,
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::queries::GetFunctionInput;
    use dex_connectors_sdk::{
        CallId, ConnectionRef, OperationRef, Query, QueryAttempt, SecretString,
        StaticCredentialProvider,
    };
    use providerhttp::{ProviderHttpResponse, ProviderHttpTransport, ResponseHeaders};
    use std::{collections::HashMap, io::Cursor};

    struct EchoedSession;

    impl ProviderHttpTransport for EchoedSession {
        fn send(
            &self,
            request: &ProviderHttpRequest,
            _: Duration,
        ) -> Result<ProviderHttpResponse, ProviderHttpError> {
            assert!(request.headers.iter().any(|(name,value)|name=="X-Amz-Security-Token" && value=="session-value"));
            let authorization = request
                .headers
                .iter()
                .find(|(name, _)| name == "Authorization")
                .unwrap();
            assert!(
                authorization
                    .1
                    .contains("SignedHeaders=host;x-amz-date;x-amz-security-token")
            );
            let body=br#"{"Configuration":{"FunctionName":"test-function","FunctionArn":"arn:\u0073ession-value"}}"#;
            Ok(ProviderHttpResponse::new(
                200,
                ResponseHeaders::default(),
                Box::new(Cursor::new(body)),
            ))
        }
    }

    #[test]
    fn signs_session_token_and_excludes_decoded_credential_echo() {
        let connection = ConnectionRef::new("amazon-lambda", "test");
        let credentials = Credentials::new(
            SecretString::new("synthetic-access"),
            SecretString::new("synthetic-secret"),
            Some(SecretString::new("session-value")),
        );
        let source =
            StaticCredentialProvider::new(HashMap::from([(connection.clone(), credentials)]));
        let http =
            ProviderHttpClient::with_transport(Arc::new(EchoedSession), Duration::from_secs(15))
                .unwrap();
        let client = Arc::new(
            Client::with_transport(Config::default(), Arc::new(source), http, SystemTime::now)
                .unwrap(),
        );
        let call = Call::new(
            CallId::new("00000000-0000-4000-8000-000000000001"),
            connection,
            OperationRef::new("amazon-lambda", "getFunction"),
        )
        .unwrap();
        let result = client.get_function().invoke(
            &call,
            &GetFunctionInput {
                function_name: "test-function".into(),
            },
        );
        let QueryAttempt::Branch { branch, value, .. } = result else {
            panic!("expected a terminal authentication branch")
        };
        assert_eq!(branch, "defect");
        assert!(value.arn.is_empty());
    }
}
