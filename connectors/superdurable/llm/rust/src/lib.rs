// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Portable text-generation provider protocols.
pub mod responses;
mod responses_request;
pub use responses_request::encode_responses_request;
pub mod chat;
pub mod chat_provider;
pub mod connection;
pub mod exchange;
pub mod gateway;
pub mod gemini;
pub mod messages;
pub mod messages_request;
pub mod named_provider;
pub mod query_result;
mod schema_constraints;
mod generated_definitions;
mod operation;
pub use operation::{GenerateTextQuery,new_generate_text_step};
