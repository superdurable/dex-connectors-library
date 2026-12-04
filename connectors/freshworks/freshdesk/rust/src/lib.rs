// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Freshdesk ticket operations and change triggers in Dex Flows.

#[rustfmt::skip]
mod generated_definitions;
mod client;
mod create;
mod dispatch;
mod note;
mod queries;
mod ticket_events;
mod ticket_trigger;
mod tickets;
mod update;

pub use client::{Client, Config, Credentials};
pub use create::*;
pub use generated_trigger_bindings::{TicketChangedTrigger, define_ticket_changed_trigger_binding};
pub use note::*;
pub use queries::*;
pub use ticket_events::{TicketChangeKind, TicketChangedEvent, TicketChangedTriggerConfiguration};
pub use ticket_trigger::*;
pub use tickets::*;
pub use update::*;

#[rustfmt::skip]
mod generated_trigger_bindings;
