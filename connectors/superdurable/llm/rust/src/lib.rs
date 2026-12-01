// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Portable text-generation provider protocols.
pub mod responses;
mod responses_request;
pub use responses_request::encode_responses_request;
