// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// ListSitesInput requests the default Netlify sites page.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct ListSitesInput {}

/// Site is a Netlify site summary.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct Site {
    /// ID is the API site identifier, shown as Project ID in Netlify.
    #[serde(rename = "id", deserialize_with = "provider_string")]
    pub id: String,
    /// Name is the site name.
    #[serde(rename = "name", deserialize_with = "provider_string")]
    pub name: String,
    /// URL is the site's public URL.
    #[serde(rename = "url", deserialize_with = "provider_string")]
    pub url: String,
    /// AdminURL links to the Netlify management page.
    #[serde(rename = "admin_url", deserialize_with = "provider_string")]
    pub admin_url: String,
}

/// SitesPage contains the returned sites.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct SitesPage {
    /// Sites contains one provider page, possibly empty.
    #[serde(rename = "sites")]
    pub sites: Vec<Site>,
}

/// ListDeploysInput names the site whose deploys are listed.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct ListDeploysInput {
    /// SiteID is the API site ID or accepted site domain.
    #[serde(rename = "siteId")]
    pub site_id: String,
}

/// Deploy is a Netlify deploy summary.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct Deploy {
    /// ID is the deployment identifier.
    #[serde(rename = "id", deserialize_with = "provider_string")]
    pub id: String,
    /// SiteID identifies its Netlify site.
    #[serde(rename = "site_id", deserialize_with = "provider_string")]
    pub site_id: String,
    /// State is the provider-reported deployment state.
    #[serde(rename = "state", deserialize_with = "provider_string")]
    pub state: String,
    /// URL is the deployment URL.
    #[serde(rename = "url", deserialize_with = "provider_string")]
    pub url: String,
}

/// DeploysPage contains the returned deploys.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct DeploysPage {
    /// Deploys contains one provider page, possibly empty.
    #[serde(rename = "deploys")]
    pub deploys: Vec<Deploy>,
}

/// GetSiteInput identifies one Netlify site by Project ID or accepted domain.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct GetSiteInput {
    /// SiteID is the Project ID or accepted site domain.
    #[serde(rename = "siteId")]
    pub site_id: String,
}

/// GetDeployInput identifies one deploy within a Netlify site.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct GetDeployInput {
    /// SiteID is the Project ID or accepted site domain.
    #[serde(rename = "siteId")]
    pub site_id: String,
    /// DeployID is the deploy identifier from a deploy listing.
    #[serde(rename = "deployId")]
    pub deploy_id: String,
}

/// DeleteSiteInput identifies the site to delete.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct DeleteSiteInput {
    /// SiteID is the Netlify Project ID.
    #[serde(rename = "siteId")]
    pub site_id: String,
}

/// DeletedSite identifies the site removed by Netlify.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct DeletedSite {
    /// SiteID is the Netlify Project ID.
    #[serde(rename = "siteId")]
    pub site_id: String,
}

/// CancelDeployInput identifies the deploy to cancel.
#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(default)]
pub struct CancelDeployInput {
    /// DeployID is the deploy identifier from a deploy listing.
    #[serde(rename = "deployId")]
    pub deploy_id: String,
}

fn provider_string<'de, D: serde::Deserializer<'de>>(deserializer: D) -> Result<String, D::Error> {
    Ok(Option::<String>::deserialize(deserializer)?.unwrap_or_default())
}
