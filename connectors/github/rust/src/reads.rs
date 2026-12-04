// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{
    AuthenticatedProfile, Client, GetAuthenticatedProfileInput, ListPublicRepositoriesInput,
    PublicRepositories, Repository, generated_definitions,
    transport::{ID, RequestFailure},
};
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    Rfc3339NanoTimestamp, ValidationError,
};
use serde::{Deserialize, Deserializer, de::DeserializeOwned};
use std::{cmp::Reverse, collections::BTreeMap, sync::Arc};

const PROFILE: &str = "getAuthenticatedProfile";
const PUBLIC_REPOSITORIES: &str = "listPublicRepositories";

impl Client {
    /// Bind the Query that reads the authenticated profile and its verified primary email.
    pub fn get_authenticated_profile(self: &Arc<Self>) -> GetAuthenticatedProfileOperation {
        GetAuthenticatedProfileOperation(self.clone())
    }

    /// Bind the Query that lists public repositories owned by a GitHub login.
    pub fn list_public_repositories(self: &Arc<Self>) -> ListPublicRepositoriesOperation {
        ListPublicRepositoriesOperation(self.clone())
    }
}

/// Read the authenticated GitHub profile with a verified primary address.
pub struct GetAuthenticatedProfileOperation(Arc<Client>);

impl Query for GetAuthenticatedProfileOperation {
    type Input = GetAuthenticatedProfileInput;
    type Output = AuthenticatedProfile;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::GetAuthenticatedProfile::definition()
    }

    fn invoke(&self, call: &Call<'_>, _: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read_profile(call) {
            Ok((profile, receipt)) => QueryAttempt::branch("profileLoaded", profile, receipt, None),
            Err(result) => result.attempt(PROFILE),
        }
    }
}

impl GetAuthenticatedProfileOperation {
    fn read_profile(
        &self,
        call: &Call<'_>,
    ) -> Result<(AuthenticatedProfile, Receipt), RequestFailure> {
        let mut keys = self.0.resolve(call)?;
        let profile_response = self.0.get(call, &mut keys, "/user", [])?;
        let receipt = profile_response.receipt();
        self.0.classify(&profile_response, receipt.clone())?;
        profile_response.public_scopes(receipt.clone())?;
        let profile: UserRecord = decode(&profile_response.body, &receipt)?;
        if profile.id <= 0 || profile.login.trim().is_empty() {
            return Err(RequestFailure::malformed(receipt));
        }
        let emails = self.0.get(
            call,
            &mut keys,
            "/user/emails",
            [("per_page", "100".into())],
        )?;
        let mut combined = emails.receipt();
        combined
            .metadata
            .insert("profileRequestId".into(), receipt.provider_request_id);
        combined.metadata.insert(
            "emailRequestId".into(),
            combined.provider_request_id.clone(),
        );
        self.0.classify(&emails, combined.clone())?;
        emails.public_scopes(combined.clone())?;
        let addresses: Option<Vec<EmailRecord>> = decode(&emails.body, &combined)?;
        let verified = addresses
            .unwrap_or_default()
            .into_iter()
            .filter(|email| email.primary && email.verified)
            .map(|email| email.email.trim().to_lowercase())
            .find(|email| verified_address(email))
            .ok_or_else(|| {
                RequestFailure::branch(
                    "verifiedEmailRequired",
                    FailureKind::Authentication,
                    combined.clone(),
                )
            })?;
        Ok((profile.output(verified), combined))
    }
}

/// List a bounded set of public repositories in descending push order.
pub struct ListPublicRepositoriesOperation(Arc<Client>);

impl Query for ListPublicRepositoriesOperation {
    type Input = ListPublicRepositoriesInput;
    type Output = PublicRepositories;

    fn definition(&self) -> QueryDefinition {
        generated_definitions::ListPublicRepositories::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<Self::Output> {
        match self.read_pages(call, input) {
            Ok((repositories, receipt)) => {
                QueryAttempt::branch("repositoriesLoaded", repositories, receipt, None)
            }
            Err(result) => result.attempt(PUBLIC_REPOSITORIES),
        }
    }
}

impl ListPublicRepositoriesOperation {
    fn read_pages(
        &self,
        call: &Call<'_>,
        input: &ListPublicRepositoriesInput,
    ) -> Result<(PublicRepositories, Receipt), RequestFailure> {
        let login = input.login.trim();
        let limit = if input.limit == 0 {
            Some(self.0.default_repositories)
        } else {
            usize::try_from(input.limit).ok()
        };
        let Some(limit) =
            limit.filter(|max| is_login(login) && (1..=self.0.max_repositories).contains(max))
        else {
            return Err(RequestFailure::branch(
                "defect",
                FailureKind::Validation,
                Receipt::default(),
            ));
        };
        let path = format!("/users/{login}/repos");
        let mut keys = self.0.resolve(call)?;
        let mut repositories = BTreeMap::new();
        let mut truncated = false;
        let mut page = 1u64;
        let receipt = loop {
            let response = self.0.get(
                call,
                &mut keys,
                &path,
                [
                    ("type", "owner".into()),
                    ("sort", "pushed".into()),
                    ("direction", "desc".into()),
                    ("per_page", "100".into()),
                    ("page", page.to_string()),
                ],
            )?;
            let mut receipt = response.receipt();
            receipt
                .metadata
                .insert("pagesRead".into(), page.to_string());
            self.0.classify(&response, receipt.clone())?;
            response.public_scopes(receipt.clone())?;
            let entries: Option<Vec<RepositoryRecord>> = decode(&response.body, &receipt)?;
            let entries = entries.unwrap_or_default();
            let is_empty = entries.is_empty();
            for record in entries {
                if record.id <= 0
                    || record.private
                    || !matches!(record.visibility.as_str(), "" | "public")
                    || repositories.contains_key(&record.id)
                {
                    continue;
                }
                if repositories.len() == limit {
                    truncated = true;
                    break;
                }
                repositories.insert(record.id, record.output());
            }
            let next = response
                .header("Link")
                .split(',')
                .any(|link| link.contains("rel=\"next\""));
            if repositories.len() == limit {
                truncated |= next;
                break receipt;
            }
            if !next || is_empty {
                break receipt;
            }
            page = page
                .checked_add(1)
                .ok_or_else(|| RequestFailure::malformed(receipt))?;
        };
        let mut repositories: Vec<_> = repositories.into_values().collect();
        repositories.sort_by_key(|repo| {
            (
                Reverse(
                    repo.pushed_at
                        .as_ref()
                        .map(Rfc3339NanoTimestamp::unix_nanoseconds),
                ),
                repo.id,
            )
        });
        Ok((
            PublicRepositories {
                repositories,
                truncated,
            },
            receipt,
        ))
    }
}

/// Build the authenticated profile Query Step.
pub fn new_get_authenticated_profile_step<I>(
    config: QueryStepConfig<I, GetAuthenticatedProfileOperation>,
) -> Result<QueryStep<I, GetAuthenticatedProfileOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

/// Build the public repositories Query Step.
pub fn new_list_public_repositories_step<I>(
    config: QueryStepConfig<I, ListPublicRepositoriesOperation>,
) -> Result<QueryStep<I, ListPublicRepositoriesOperation>, ValidationError> {
    require_provider(&config.connection.provider)?;
    QueryStep::new(config)
}

pub(crate) fn require_provider(provider: &str) -> Result<(), ValidationError> {
    if provider == ID {
        Ok(())
    } else {
        Err(ValidationError::new("GitHub connection provider differs"))
    }
}

pub(crate) fn is_login(login: &str) -> bool {
    let bytes = login.as_bytes();
    (1..=39).contains(&bytes.len())
        && bytes[0].is_ascii_alphanumeric()
        && bytes[bytes.len() - 1].is_ascii_alphanumeric()
        && bytes
            .iter()
            .all(|&value| value.is_ascii_alphanumeric() || value == b'-')
}

fn verified_address(email: &str) -> bool {
    email.len() <= 320
        && !email.contains(['<', '>', '\r', '\n', '(', ')'])
        && email.rsplit_once('@').is_some_and(|(local, domain)| {
            !local.is_empty() && !domain.is_empty() && !domain.chars().any(char::is_whitespace)
        })
        && mailparse::addrparse(email).is_ok_and(|list| {
            matches!(
                list.as_slice(), [mailparse::MailAddr::Single(value)]
                    if value.display_name.is_none() && value.addr == email
            )
        })
}

pub(crate) fn decode<T: DeserializeOwned>(
    body: &[u8],
    receipt: &Receipt,
) -> Result<T, RequestFailure> {
    serde_json::from_slice(body).map_err(|_| RequestFailure::malformed(receipt.clone()))
}

pub(crate) fn bounded(value: &str, maximum: usize) -> String {
    let value = value.trim();
    value[..value.floor_char_boundary(maximum.min(value.len()))].to_owned()
}

pub(crate) fn safe_url(value: &str) -> String {
    let value = bounded(value, 2048);
    match url::Url::parse(&value) {
        Ok(parsed)
            if matches!(parsed.scheme(), "http" | "https")
                && parsed.host_str().is_some()
                && parsed.username().is_empty()
                && parsed.password().is_none() =>
        {
            value.replace(' ', "%20")
        }
        _ => String::new(),
    }
}

pub(crate) fn null_as_default<'de, D: Deserializer<'de>, T: Default + Deserialize<'de>>(
    value: D,
) -> Result<T, D::Error> {
    Ok(Option::<T>::deserialize(value)?.unwrap_or_default())
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct UserRecord {
    #[serde(deserialize_with = "null_as_default")]
    id: i64,
    #[serde(deserialize_with = "null_as_default")]
    login: String,
    #[serde(deserialize_with = "null_as_default")]
    name: String,
    #[serde(deserialize_with = "null_as_default")]
    avatar_url: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    #[serde(deserialize_with = "null_as_default")]
    company: String,
    #[serde(deserialize_with = "null_as_default")]
    blog: String,
    #[serde(deserialize_with = "null_as_default")]
    location: String,
    #[serde(deserialize_with = "null_as_default")]
    bio: String,
    #[serde(deserialize_with = "null_as_default")]
    twitter_username: String,
    #[serde(deserialize_with = "null_as_default")]
    public_repos: i64,
    #[serde(deserialize_with = "null_as_default")]
    followers: i64,
    #[serde(deserialize_with = "null_as_default")]
    following: i64,
    created_at: Option<Rfc3339NanoTimestamp>,
    updated_at: Option<Rfc3339NanoTimestamp>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct RepositoryRecord {
    #[serde(deserialize_with = "null_as_default")]
    id: i64,
    #[serde(deserialize_with = "null_as_default")]
    name: String,
    #[serde(deserialize_with = "null_as_default")]
    full_name: String,
    #[serde(deserialize_with = "null_as_default")]
    private: bool,
    #[serde(deserialize_with = "null_as_default")]
    visibility: String,
    #[serde(deserialize_with = "null_as_default")]
    html_url: String,
    #[serde(deserialize_with = "null_as_default")]
    description: String,
    #[serde(deserialize_with = "null_as_default")]
    homepage: String,
    #[serde(deserialize_with = "null_as_default")]
    language: String,
    #[serde(deserialize_with = "null_as_default")]
    topics: Vec<String>,
    #[serde(deserialize_with = "null_as_default")]
    fork: bool,
    #[serde(deserialize_with = "null_as_default")]
    archived: bool,
    #[serde(deserialize_with = "null_as_default")]
    disabled: bool,
    #[serde(deserialize_with = "null_as_default")]
    stargazers_count: i64,
    #[serde(deserialize_with = "null_as_default")]
    forks_count: i64,
    #[serde(deserialize_with = "null_as_default")]
    open_issues_count: i64,
    created_at: Option<Rfc3339NanoTimestamp>,
    updated_at: Option<Rfc3339NanoTimestamp>,
    pushed_at: Option<Rfc3339NanoTimestamp>,
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct EmailRecord {
    #[serde(deserialize_with = "null_as_default")]
    email: String,
    #[serde(deserialize_with = "null_as_default")]
    primary: bool,
    #[serde(deserialize_with = "null_as_default")]
    verified: bool,
}

impl UserRecord {
    fn output(self, email: String) -> AuthenticatedProfile {
        AuthenticatedProfile {
            subject: self.id.to_string(),
            login: bounded(&self.login, 100),
            name: bounded(&self.name, 256),
            verified_email: email,
            avatar_url: safe_url(&self.avatar_url),
            profile_url: safe_url(&self.html_url),
            company: bounded(&self.company, 256),
            blog_url: safe_url(&self.blog),
            location: bounded(&self.location, 256),
            bio: bounded(&self.bio, 1024),
            twitter_username: bounded(&self.twitter_username, 100),
            public_repos: self.public_repos.max(0),
            followers: self.followers.max(0),
            following: self.following.max(0),
            created_at: self.created_at,
            updated_at: self.updated_at,
        }
    }
}

impl RepositoryRecord {
    fn output(self) -> Repository {
        Repository {
            id: self.id,
            name: bounded(&self.name, 256),
            full_name: bounded(&self.full_name, 512),
            description: bounded(&self.description, 1024),
            profile_url: safe_url(&self.html_url),
            homepage_url: safe_url(&self.homepage),
            language: bounded(&self.language, 128),
            topics: self
                .topics
                .into_iter()
                .take(100)
                .map(|topic| bounded(&topic, 64))
                .filter(|topic| !topic.is_empty())
                .collect(),
            fork: self.fork,
            archived: self.archived,
            disabled: self.disabled,
            stargazers_count: self.stargazers_count.max(0),
            forks_count: self.forks_count.max(0),
            open_issues_count: self.open_issues_count.max(0),
            created_at: self.created_at,
            updated_at: self.updated_at,
            pushed_at: self.pushed_at,
        }
    }
}
