// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::client::RequestError;
use crate::generated_definitions::{GetTicket, SearchTickets};
use crate::tickets::{ConversationWire, RequesterWire, TicketWire};
use crate::{Client, Ticket, TicketConversation, TicketRequester};
use chrono::NaiveDate;
use dex_connectors_sdk::{
    Call, FailureKind, Query, QueryAttempt, QueryDefinition, QueryStep, QueryStepConfig, Receipt,
    ValidationError,
};
use regex::Regex;
use serde::{Deserialize, Serialize};
use std::{
    collections::HashSet,
    net::IpAddr,
    sync::{Arc, LazyLock},
};

/// Identifies one Freshdesk ticket and bounds its first conversation page.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct GetTicketInput {
    /// The positive ticket ID.
    pub ticket_id: i64,
    /// Maximum conversation count, from 1 through 20. Zero uses 10.
    #[serde(default)]
    pub conversation_limit: i64,
}

/// The full ticket, its requester, and one page of first conversations.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TicketDetails {
    /// Ticket, including its plain-text description and tags.
    pub ticket: Ticket,
    /// Embedded contact when Freshdesk includes it.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub requester: Option<TicketRequester>,
    /// The first conversations ordered oldest first.
    pub conversations: Vec<TicketConversation>,
    /// Whether there is another conversation page.
    #[serde(default, skip_serializing_if = "std::ops::Not::not")]
    pub has_more_conversations: bool,
}

/// Selects one page of tickets with a Freshdesk filter expression.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub struct SearchTicketsInput {
    /// Match any listed status, including custom Freshdesk statuses.
    pub statuses: Vec<i64>,
    /// Match any listed priority from 1 through 4.
    pub priorities: Vec<i64>,
    /// Match any listed tag.
    pub tags: Vec<String>,
    /// UTC update date in YYYY-MM-DD, or blank.
    pub updated_since_date: String,
    /// Optional requester email, resolved before filtering tickets.
    pub requester_email: String,
    /// Page from 1 through 10. Zero uses the first page.
    pub page: i64,
}

/// One page of search results, with the provider's original total.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct SearchTicketsOutput {
    /// Matching tickets without their descriptions.
    pub tickets: Vec<Ticket>,
    /// Provider match count before the optional requester filter.
    pub total_matched: i64,
    /// Next page number, or zero for the last page.
    #[serde(default, skip_serializing_if = "is_zero")]
    pub next_page: i64,
}

/// Reads one ticket, its requester, and its first conversations.
pub struct GetTicketOperation(Arc<Client>);
/// Searches one page using typed filters and optional contact lookup.
pub struct SearchTicketsOperation(Arc<Client>);

impl Client {
    /// Bind the ticket detail query.
    pub fn get_ticket(self: &Arc<Self>) -> GetTicketOperation {
        GetTicketOperation(self.clone())
    }

    /// Bind the filtered ticket search.
    pub fn search_tickets(self: &Arc<Self>) -> SearchTicketsOperation {
        SearchTicketsOperation(self.clone())
    }
}

/// Bind getTicket to a Dex Step with the configured branches.
pub fn new_get_ticket_step<Input>(
    config: QueryStepConfig<Input, GetTicketOperation>,
) -> Result<QueryStep<Input, GetTicketOperation>, ValidationError> {
    if config.connection.provider != "freshdesk" {
        return Err(ValidationError::new(
            "Freshdesk connection provider differs",
        ));
    }
    QueryStep::new(config)
}

/// Bind searchTickets to a Dex Step with the configured branches.
pub fn new_search_tickets_step<Input>(
    config: QueryStepConfig<Input, SearchTicketsOperation>,
) -> Result<QueryStep<Input, SearchTicketsOperation>, ValidationError> {
    if config.connection.provider != "freshdesk" {
        return Err(ValidationError::new(
            "Freshdesk connection provider differs",
        ));
    }
    QueryStep::new(config)
}

impl Query for GetTicketOperation {
    type Input = GetTicketInput;
    type Output = TicketDetails;

    fn definition(&self) -> QueryDefinition {
        GetTicket::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<TicketDetails> {
        const OPERATION: &str = "getTicket";
        let bare_receipt = || Receipt {
            provider_object_id: input.ticket_id.to_string(),
            ..Receipt::default()
        };
        if input.ticket_id <= 0 || !(0..=20).contains(&input.conversation_limit) {
            return invalid_input(
                OPERATION,
                "A positive ticket ID and conversation limit from 0 through 20 are required",
            );
        }
        let key = match self.0.resolve(call) {
            Ok(key) => key,
            Err(error) => return error.attempt(OPERATION, Receipt::default()),
        };
        let path = format!("/tickets/{}", input.ticket_id);
        let reply = match self.0.get(&path, &[("include", "requester")], &key, true) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, bare_receipt()),
        };
        let mut details = match decode_details(&reply.body, input.ticket_id) {
            Some(details) => details,
            None => return malformed(OPERATION, reply.receipt(Some(input.ticket_id))),
        };
        let limit = if input.conversation_limit == 0 {
            10
        } else {
            input.conversation_limit
        };
        let reply = match self.0.get(
            &format!("{path}/conversations"),
            &[("page", "1"), ("per_page", &limit.to_string())],
            &key,
            true,
        ) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, bare_receipt()),
        };
        let receipt = reply.receipt(Some(input.ticket_id));
        let Some(conversations) = decode_conversations(&reply.body, limit as usize) else {
            return malformed(OPERATION, receipt);
        };
        details.conversations = conversations;
        details.has_more_conversations = reply.headers.entries().iter().any(|(name, value)| {
            name.eq_ignore_ascii_case("Link") && value.contains("rel=\"next\"")
        });
        QueryAttempt::branch("found", details, receipt, None)
    }
}

impl Query for SearchTicketsOperation {
    type Input = SearchTicketsInput;
    type Output = SearchTicketsOutput;

    fn definition(&self) -> QueryDefinition {
        SearchTickets::definition()
    }

    fn invoke(&self, call: &Call<'_>, input: &Self::Input) -> QueryAttempt<SearchTicketsOutput> {
        const OPERATION: &str = "searchTickets";
        let filter = match build_ticket_filter_query(input) {
            Ok(filter) => filter,
            Err(error) => return invalid_input(OPERATION, error),
        };
        if !(0..=10).contains(&input.page)
            || (!input.requester_email.is_empty() && !valid_email(&input.requester_email))
        {
            return invalid_input(
                OPERATION,
                "Page must be 0 through 10 and requester email must be a bare address",
            );
        }
        let key = match self.0.resolve(call) {
            Ok(key) => key,
            Err(error) => return error.attempt(OPERATION, Receipt::default()),
        };
        let ids = if input.requester_email.is_empty() {
            None
        } else {
            let contacts = match self.0.get(
                "/contacts",
                &[("email", &input.requester_email)],
                &key,
                false,
            ) {
                Ok(reply) => reply,
                Err(error) => return error.attempt(OPERATION, Receipt::default()),
            };
            let Some(ids) = requester_ids(&contacts.body, &input.requester_email) else {
                return malformed(OPERATION, contacts.receipt(None));
            };
            if ids.is_empty() {
                return QueryAttempt::branch(
                    "searched",
                    SearchTicketsOutput::default(),
                    contacts.receipt(None),
                    None,
                );
            }
            Some(ids)
        };
        let page = input.page.max(1);
        let reply = match self.0.get(
            "/search/tickets",
            &[
                ("query", &format!("\"{filter}\"")),
                ("page", &page.to_string()),
            ],
            &key,
            false,
        ) {
            Ok(reply) => reply,
            Err(error) => return error.attempt(OPERATION, Receipt::default()),
        };
        let receipt = reply.receipt(None);
        match decode_search_page(&reply.body, page, ids.as_ref()) {
            Some(result) => QueryAttempt::branch("searched", result, receipt, None),
            None => malformed(OPERATION, receipt),
        }
    }
}

/// Build the unquoted provider filter from typed values. Requester filtering is performed separately.
pub fn build_ticket_filter_query(input: &SearchTicketsInput) -> Result<String, &'static str> {
    static TAG_PATTERN: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(r"^[A-Za-z0-9](?:[A-Za-z0-9 _./+-]{0,62}[A-Za-z0-9_./+-])?$")
            .expect("Freshdesk tag pattern")
    });
    let mut groups = Vec::new();
    let mut seen = HashSet::new();
    for (key, values) in [("status", &input.statuses), ("priority", &input.priorities)] {
        seen.clear();
        let mut terms = Vec::new();
        for &value in values {
            if (key == "status" && value < 2)
                || (key == "priority" && !(1..=4).contains(&value))
                || !seen.insert(value)
            {
                return Err("Filter contains an invalid or duplicated status or priority");
            }
            terms.push(format!("{key}:{value}"));
        }
        append_group(&mut groups, terms);
    }
    let mut seen_tags = HashSet::new();
    let mut tags = Vec::new();
    for tag in &input.tags {
        if !TAG_PATTERN.is_match(tag) || !seen_tags.insert(tag.to_ascii_lowercase()) {
            return Err("Filter contains an invalid or duplicated tag");
        }
        tags.push(format!("tag:'{tag}'"));
    }
    append_group(&mut groups, tags);
    let date = &input.updated_since_date;
    if !date.is_empty() {
        if date.len() != 10
            || !NaiveDate::parse_from_str(date, "%Y-%m-%d")
                .is_ok_and(|parsed| parsed.format("%Y-%m-%d").to_string() == *date)
        {
            return Err("updatedSinceDate must be a UTC date in YYYY-MM-DD");
        }
        groups.push(format!("updated_at:>'{date}'"));
    }
    if groups.is_empty() {
        return Err("At least one status, priority, tag, or update date is required");
    }
    let filter = groups.join(" AND ");
    if filter.len() + 2 > 512 {
        return Err("Freshdesk filter exceeds 512 bytes including quotes");
    }
    Ok(filter)
}

fn append_group(groups: &mut Vec<String>, mut terms: Vec<String>) {
    match terms.len() {
        0 => {}
        1 => groups.push(terms.pop().expect("single term")),
        _ => groups.push(format!("({})", terms.join(" OR "))),
    }
}

fn decode_details(body: &[u8], expected_id: i64) -> Option<TicketDetails> {
    #[derive(Deserialize)]
    struct Embedded {
        requester: Option<RequesterWire>,
    }
    let ticket = serde_json::from_slice::<TicketWire>(body).ok()?.decode()?;
    if ticket.id != expected_id {
        return None;
    }
    let embedded = serde_json::from_slice::<Embedded>(body).ok()?;
    let requester = match embedded.requester {
        Some(requester) if requester.id > 0 && requester.id != ticket.requester_id => return None,
        Some(requester) if requester.id > 0 => Some(TicketRequester {
            id: requester.id,
            name: requester.name,
            email: requester.email,
        }),
        _ => None,
    };
    Some(TicketDetails {
        ticket,
        requester,
        conversations: Vec::new(),
        has_more_conversations: false,
    })
}

fn decode_conversations(body: &[u8], limit: usize) -> Option<Vec<TicketConversation>> {
    let rows = serde_json::from_slice::<Option<Vec<ConversationWire>>>(body)
        .ok()?
        .unwrap_or_default();
    if rows.len() > limit {
        return None;
    }
    let mut conversations = rows
        .into_iter()
        .map(ConversationWire::decode)
        .collect::<Option<Vec<_>>>()?;
    conversations.sort_by_key(|(created_at, item)| (*created_at, item.id));
    Some(conversations.into_iter().map(|(_, item)| item).collect())
}

fn requester_ids(body: &[u8], email: &str) -> Option<HashSet<i64>> {
    let contacts = serde_json::from_slice::<Option<Vec<RequesterWire>>>(body)
        .ok()?
        .unwrap_or_default();
    let matcher = Regex::new(&format!(r"(?i)\A{}\z", regex::escape(email))).ok()?;
    let mut ids = HashSet::new();
    for contact in contacts {
        if contact.id <= 0 {
            return None;
        }
        if matcher.is_match(&contact.email) {
            ids.insert(contact.id);
        }
    }
    Some(ids)
}

fn decode_search_page(
    body: &[u8],
    page: i64,
    ids: Option<&HashSet<i64>>,
) -> Option<SearchTicketsOutput> {
    #[derive(Deserialize)]
    struct Page {
        total: i64,
        results: Vec<TicketWire>,
    }
    let wire = serde_json::from_slice::<Page>(body).ok()?;
    if wire.total < 0 || wire.results.len() > 30 {
        return None;
    }
    let mut tickets = Vec::new();
    for row in wire.results {
        let mut ticket = row.decode()?;
        if ids.is_some_and(|ids| !ids.contains(&ticket.requester_id)) {
            continue;
        }
        ticket.description.clear();
        ticket.is_description_truncated = false;
        tickets.push(ticket);
    }
    let next_page = if page < 10 && page * 30 < wire.total {
        page + 1
    } else {
        0
    };
    Some(SearchTicketsOutput {
        tickets,
        total_matched: wire.total,
        next_page,
    })
}

fn valid_email(email: &str) -> bool {
    if email.contains([' ', '"', '\'', '(', ')', '<', '>', ',', ';']) {
        return false;
    }
    let Some((local, domain)) = email.split_once('@') else {
        return false;
    };
    dot_atom(local)
        && if let Some(address) = domain
            .strip_prefix('[')
            .and_then(|value| value.strip_suffix(']'))
        {
            address.parse::<IpAddr>().is_ok()
        } else {
            dot_atom(domain)
        }
}

fn dot_atom(value: &str) -> bool {
    !value.is_empty()
        && !value.starts_with('.')
        && !value.ends_with('.')
        && !value.contains("..")
        && value
            .chars()
            .all(|c| !c.is_ascii() || (c.is_ascii_graphic() && !r#"()<>[]:;@\,""#.contains(c)))
}

fn is_zero(value: &i64) -> bool {
    *value == 0
}

fn malformed<T: Default>(operation: &str, receipt: Receipt) -> QueryAttempt<T> {
    RequestError::Branch(
        "invalidResponse",
        FailureKind::Protocol,
        "Freshdesk returned malformed provider data",
    )
    .attempt(operation, receipt)
}

fn invalid_input<T: Default>(operation: &str, message: &'static str) -> QueryAttempt<T> {
    RequestError::Branch("defect", FailureKind::Validation, message)
        .attempt(operation, Receipt::default())
}
