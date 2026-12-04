// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::{models::*, provider_fields::BalanceFields as Fields};

pub(super) fn valid_date(text: &str) -> bool {
    let b = text.as_bytes();
    if b.len() != 10
        || b[4] != b'-'
        || b[7] != b'-'
        || !b
            .iter()
            .enumerate()
            .all(|(i, c)| i == 4 || i == 7 || c.is_ascii_digit())
    {
        return false;
    }
    let year = text[..4].parse::<u16>().unwrap();
    let days = match &text[5..7] {
        "01" | "03" | "05" | "07" | "08" | "10" | "12" => 31,
        "04" | "06" | "09" | "11" => 30,
        "02" if year.is_multiple_of(400)
            || (year.is_multiple_of(4) && !year.is_multiple_of(100)) =>
        {
            29
        }
        "02" => 28,
        _ => return false,
    };
    matches!(text[8..].parse::<u8>(),Ok(day) if day>0 && day<=days)
}

fn next_cursor(next: &str, path: &str) -> Option<String> {
    if next.is_empty() {
        return Some(String::new());
    }
    let (scheme, rest) = next.split_once("://")?;
    if !scheme.eq_ignore_ascii_case("https") {
        return None;
    }
    let rest = rest.strip_prefix("api.harvestapp.com/")?;
    let rest = rest.strip_suffix('#').unwrap_or(rest);
    if rest.contains('#') {
        return None;
    }
    let (resource, params) = rest.split_once('?')?;
    if percent_encoding::percent_decode_str(resource)
        .decode_utf8()
        .ok()?
        != format!("v2/{path}")
    {
        return None;
    }
    let cursor = form_urlencoded::parse(params.as_bytes())
        .find(|(key, _)| key == "cursor")?
        .1;
    valid_cursor(&cursor).then(|| cursor.into_owned())
}

pub(crate) fn valid_cursor(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 128
        && value
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}
fn page<T>(root: Fields, field: &str, decode: fn(Fields) -> Option<T>) -> Option<(Vec<T>, String)> {
    let rows: Vec<Option<Fields>> = root.optional(field).ok()??;
    let links: Fields = root.optional("links").ok()?.unwrap_or_default();
    let next = next_cursor(
        &links.optional::<String>("next").ok()?.unwrap_or_default(),
        field,
    )?;
    Some((
        rows.into_iter()
            .map(|row| decode(row.unwrap_or_default()))
            .collect::<Option<_>>()?,
        next,
    ))
}

pub(crate) fn invoice_state(state: &str) -> bool {
    matches!(state, "draft" | "open" | "paid" | "closed")
}
pub(crate) fn estimate_state(state: &str) -> bool {
    matches!(state, "draft" | "sent" | "accepted" | "declined")
}
pub(crate) fn company_record(row: Fields) -> Option<CompanyRecord> {
    let value = CompanyRecord {
        name: row.optional("name").ok()?.unwrap_or_default(),
        full_domain: row.optional("full_domain").ok()?.unwrap_or_default(),
        is_active: row.optional("is_active").ok()?.unwrap_or_default(),
        wants_timestamp_timers: row
            .optional("wants_timestamp_timers")
            .ok()?
            .unwrap_or_default(),
        weekly_capacity_seconds: row.optional("weekly_capacity").ok()?.unwrap_or_default(),
    };
    (!value.name.is_empty() && !value.full_domain.is_empty() && value.weekly_capacity_seconds >= 0)
        .then_some(value)
}
pub(crate) fn client_record(row: Fields) -> Option<ClientRecord> {
    read_client_record(row, true)
}
fn read_client_record(row: Fields, detail: bool) -> Option<ClientRecord> {
    let value = ClientRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        name: row.optional("name").ok()?.unwrap_or_default(),
        is_active: row.optional("is_active").ok()?.unwrap_or_default(),
        address: row.optional("address").ok()?.unwrap_or_default(),
        currency: row.optional("currency").ok()?.unwrap_or_default(),
    };
    (!detail || (value.id > 0 && !value.name.is_empty())).then_some(value)
}
pub(crate) fn client_page(root: Fields) -> Option<ClientPage> {
    let (clients, next_cursor) = page(root, "clients", |row| read_client_record(row, false))?;
    Some(ClientPage {
        clients,
        next_cursor,
    })
}
pub(crate) fn contact_record(row: Fields) -> Option<ContactRecord> {
    let value = ContactRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        client_id: row
            .optional::<Fields>("client")
            .ok()?
            .unwrap_or_default()
            .optional("id")
            .ok()?
            .unwrap_or_default(),
        first_name: row.optional("first_name").ok()?.unwrap_or_default(),
        last_name: row.optional("last_name").ok()?.unwrap_or_default(),
        email: row.optional("email").ok()?.unwrap_or_default(),
    };
    (value.id > 0
        && value.client_id > 0
        && !value.first_name.is_empty()
        && !value.last_name.is_empty())
    .then_some(value)
}
pub(crate) fn contact_page(root: Fields) -> Option<ContactPage> {
    let (contacts, next_cursor) = page(root, "contacts", contact_record)?;
    Some(ContactPage {
        contacts,
        next_cursor,
    })
}
pub(crate) fn task_record(row: Fields) -> Option<TaskRecord> {
    let value = TaskRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        name: row.optional("name").ok()?.unwrap_or_default(),
        billable_by_default: row
            .optional("billable_by_default")
            .ok()?
            .unwrap_or_default(),
        default_hourly_rate: row
            .optional("default_hourly_rate")
            .ok()?
            .unwrap_or_default(),
        is_default: row.optional("is_default").ok()?.unwrap_or_default(),
        is_active: row.optional("is_active").ok()?.unwrap_or_default(),
    };
    (value.id > 0 && !value.name.is_empty() && value.default_hourly_rate >= 0.0).then_some(value)
}
pub(crate) fn task_page(root: Fields) -> Option<TaskPage> {
    let (tasks, next_cursor) = page(root, "tasks", task_record)?;
    Some(TaskPage { tasks, next_cursor })
}
pub(crate) fn invoice_record(row: Fields) -> Option<InvoiceRecord> {
    let value = InvoiceRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        client_id: row
            .optional::<Fields>("client")
            .ok()?
            .unwrap_or_default()
            .optional("id")
            .ok()?
            .unwrap_or_default(),
        number: row.optional("number").ok()?.unwrap_or_default(),
        subject: row.optional("subject").ok()?.unwrap_or_default(),
        state: row.optional("state").ok()?.unwrap_or_default(),
        amount: row.optional("amount").ok()?.unwrap_or_default(),
        due_amount: row.optional("due_amount").ok()?.unwrap_or_default(),
        issue_date: row.optional("issue_date").ok()?.unwrap_or_default(),
        due_date: row.optional("due_date").ok()?.unwrap_or_default(),
    };
    (value.id > 0 && value.client_id > 0 && invoice_state(&value.state)).then_some(value)
}
pub(crate) fn invoice_page(root: Fields) -> Option<InvoicePage> {
    let (invoices, next_cursor) = page(root, "invoices", invoice_record)?;
    Some(InvoicePage {
        invoices,
        next_cursor,
    })
}
pub(crate) fn expense_record(row: Fields) -> Option<ExpenseRecord> {
    let value = ExpenseRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        project_id: row
            .optional::<Fields>("project")
            .ok()?
            .unwrap_or_default()
            .optional("id")
            .ok()?
            .unwrap_or_default(),
        category_id: row
            .optional::<Fields>("expense_category")
            .ok()?
            .unwrap_or_default()
            .optional("id")
            .ok()?
            .unwrap_or_default(),
        notes: row.optional("notes").ok()?.unwrap_or_default(),
        total_cost: row.optional("total_cost").ok()?.unwrap_or_default(),
        spent_date: row.optional("spent_date").ok()?.unwrap_or_default(),
        billable: row.optional("billable").ok()?.unwrap_or_default(),
    };
    (value.id > 0 && value.project_id > 0 && value.category_id > 0 && valid_date(&value.spent_date))
        .then_some(value)
}
pub(crate) fn expense_page(root: Fields) -> Option<ExpensePage> {
    let (expenses, next_cursor) = page(root, "expenses", expense_record)?;
    Some(ExpensePage {
        expenses,
        next_cursor,
    })
}
pub(crate) fn estimate_record(row: Fields) -> Option<EstimateRecord> {
    let value = EstimateRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        client_id: row
            .optional::<Fields>("client")
            .ok()?
            .unwrap_or_default()
            .optional("id")
            .ok()?
            .unwrap_or_default(),
        number: row.optional("number").ok()?.unwrap_or_default(),
        subject: row.optional("subject").ok()?.unwrap_or_default(),
        state: row.optional("state").ok()?.unwrap_or_default(),
        amount: row.optional("amount").ok()?.unwrap_or_default(),
        issue_date: row.optional("issue_date").ok()?.unwrap_or_default(),
    };
    (value.id > 0 && value.client_id > 0 && estimate_state(&value.state)).then_some(value)
}
pub(crate) fn estimate_page(root: Fields) -> Option<EstimatePage> {
    let (estimates, next_cursor) = page(root, "estimates", estimate_record)?;
    Some(EstimatePage {
        estimates,
        next_cursor,
    })
}
pub(crate) fn user_record(row: Fields) -> Option<UserRecord> {
    read_user_record(row, true)
}
fn read_user_record(row: Fields, detail: bool) -> Option<UserRecord> {
    let value = UserRecord {
        id: row.optional("id").ok()?.unwrap_or_default(),
        first_name: row.optional("first_name").ok()?.unwrap_or_default(),
        last_name: row.optional("last_name").ok()?.unwrap_or_default(),
        email: row.optional("email").ok()?.unwrap_or_default(),
        is_active: row.optional("is_active").ok()?.unwrap_or_default(),
    };
    if value.id <= 0 {
        return None;
    }
    (!detail
        || (!value.first_name.is_empty() && !value.last_name.is_empty() && !value.email.is_empty()))
    .then_some(value)
}
pub(crate) fn user_page(root: Fields) -> Option<UserPage> {
    let (users, next_cursor) = page(root, "users", |row| read_user_record(row, false))?;
    Some(UserPage { users, next_cursor })
}
pub(crate) fn project(row: Fields) -> Option<Project> {
    read_project(row, true)
}
fn read_project(row: Fields, detail: bool) -> Option<Project> {
    let value = Project {
        id: row.optional("id").ok()?.unwrap_or_default(),
        name: row.optional("name").ok()?.unwrap_or_default(),
        is_active: row.optional("is_active").ok()?.unwrap_or_default(),
    };
    (!detail || (value.id > 0 && !value.name.is_empty())).then_some(value)
}
pub(crate) fn project_page(root: Fields) -> Option<ProjectPage> {
    let (projects, next_cursor) = page(root, "projects", |row| read_project(row, false))?;
    Some(ProjectPage {
        projects,
        next_cursor,
    })
}
pub(crate) fn time_entry(row: Fields) -> Option<TimeEntry> {
    read_time_entry(row, true)
}
fn read_time_entry(row: Fields, detail: bool) -> Option<TimeEntry> {
    let value = TimeEntry {
        id: row.optional("id").ok()?.unwrap_or_default(),
        project: TimeEntryProject {
            id: row
                .optional::<Fields>("project")
                .ok()?
                .unwrap_or_default()
                .optional("id")
                .ok()?
                .unwrap_or_default(),
        },
        hours: row.optional("hours").ok()?.unwrap_or_default(),
        spent_date: row.optional("spent_date").ok()?.unwrap_or_default(),
    };
    (!detail || (value.id > 0 && value.project.id > 0 && valid_date(&value.spent_date)))
        .then_some(value)
}
pub(crate) fn time_entry_page(root: Fields) -> Option<TimeEntryPage> {
    let (time_entries, next_cursor) =
        page(root, "time_entries", |row| read_time_entry(row, false))?;
    Some(TimeEntryPage {
        time_entries,
        next_cursor,
    })
}
