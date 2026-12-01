// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use serde::{Deserialize, Serialize};

/// ListSocialProfilesInput requests profiles visible to the connected user.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListSocialProfilesInput {}

/// SocialProfile contains one visible publishing channel.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SocialProfile {
    /// ID is Hootsuite's stable social profile ID.
    pub id: String,
    /// Type is the connected social network, such as FACEBOOK.
    #[serde(rename = "type")]
    pub network_type: String,
    /// Username is the account label shown by Hootsuite.
    pub username: String,
}

/// SocialProfilesPage contains the bounded list returned by Hootsuite.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SocialProfilesPage {
    /// Profiles are the connected user's visible social profiles.
    pub profiles: Vec<SocialProfile>,
}

/// GetMessageInput identifies one outbound Hootsuite message.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct GetMessageInput {
    /// ID is the decimal message ID returned by scheduling or listing.
    pub id: String,
}

/// OutboundMessage identifies one Hootsuite message and its provider state.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct OutboundMessage {
    /// ID is the stable Hootsuite message ID.
    pub id: String,
    /// State is the outbound message state assigned by Hootsuite.
    pub state: String,
    /// SocialProfileID identifies the destination profile.
    pub social_profile_id: String,
    /// ScheduledSendTime is a UTC send time when the message was scheduled.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub scheduled_send_time: String,
}

/// ListScheduledPostsInput selects one page of scheduled messages in a UTC interval.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ListScheduledPostsInput {
    /// StartTime is the inclusive UTC instant, formatted as RFC 3339 with a Z suffix.
    pub start_time: String,
    /// EndTime is the exclusive UTC instant, no later than four weeks after StartTime.
    pub end_time: String,
    /// SocialProfileID optionally filters to one ID returned by listSocialProfiles.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub social_profile_id: String,
    /// Cursor is the opaque cursor from a prior page; empty selects the first page.
    #[serde(skip_serializing_if = "String::is_empty")]
    pub cursor: String,
}

/// ScheduledPost identifies a scheduled outbound message without returning its text.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ScheduledPost {
    /// ID is Hootsuite's stable message ID.
    pub id: String,
    /// State is the provider's outbound message state.
    pub state: String,
    /// SocialProfileID is the destination social profile.
    pub social_profile_id: String,
    /// ScheduledSendTime is the UTC send instant.
    pub scheduled_send_time: String,
}

/// ScheduledPostsPage contains at most 100 scheduled messages and a continuation cursor.
#[derive(Clone, Debug, Default, Deserialize, Serialize)]
#[serde(default, rename_all = "camelCase")]
pub struct ScheduledPostsPage {
    /// Posts contains the scheduled messages in provider order.
    pub posts: Vec<ScheduledPost>,
    /// NextCursor is empty when there is no next page.
    pub next_cursor: String,
}
