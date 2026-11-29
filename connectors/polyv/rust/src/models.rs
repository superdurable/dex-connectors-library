// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// List live channel IDs available to the account.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ListChannelsInput {}
/// Live channel IDs in provider order.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ListChannelsOutput {
    /// Decimal channel IDs, including any leading zeroes.
    #[serde(rename = "channelIds")]
    pub channel_ids: Vec<String>,
}
