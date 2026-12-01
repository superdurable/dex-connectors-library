// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Google Calendar event and availability operations for Dex Flows.

mod credentials;
mod event_sync;
mod event_trigger;
#[rustfmt::skip]
mod generated_definitions;
#[rustfmt::skip]
mod generated_trigger_bindings;
mod models;
mod mutations;
mod queries;
mod responses;
mod transport;

pub use credentials::Credentials;
pub use event_sync::{EventChangeKind, EventChangedEvent, EventChangedTriggerConfiguration};
pub use event_trigger::*;
pub use generated_trigger_bindings::{EventChangedTrigger, define_event_changed_trigger_binding};
pub use models::*;
pub use mutations::*;
pub use queries::*;
pub use transport::{Client, Config};
