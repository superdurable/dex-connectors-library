// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Polling Trigger credentials, schedules and keyed provider snapshots.
//!
//! A connector's own polling source, such as Gmail's, resolves credentials with
//! [`new_trigger_credential_call`] and spaces polls with [`PollSchedule`].

mod credential;
mod schedule;
mod snapshot;

pub use credential::new_trigger_credential_call;
pub use schedule::PollSchedule;

pub use snapshot::{
    DEFAULT_KEYED_SNAPSHOT_ENTRIES, KeyedItem, KeyedSnapshotChange, KeyedSnapshotDiff,
    KeyedSnapshotOptions, apply_keyed_snapshot_changes, diff_keyed_snapshot,
};
