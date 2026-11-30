// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

use crate::resource_models::*;
use serde::de::{MapAccess, Visitor};
use serde::{Deserialize, Deserializer};
use serde_json::value::RawValue;
use std::borrow::Cow;

#[derive(Clone, Copy)]
enum Shape {
    Project,
    ProjectDetails,
    Todo,
    TodoDetails,
    Person,
    Enrollment,
    TodoList,
    Message,
    ScheduleEntry,
    Tool,
    Identity,
}

#[derive(Default)]
struct Record {
    id: i64,
    name: String,
    title: String,
    content: String,
    description: String,
    completed: bool,
    due_on: String,
    starts_on: String,
    assignees: Vec<Record>,
    subscribers: Vec<Record>,
    email_address: String,
    status: String,
    summary: String,
    starts_at: String,
    ends_at: String,
    all_day: bool,
    dock: Vec<Record>,
}

// Typed fields are applied in wire order so malformed earlier duplicates cannot disappear.
struct Members(Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Members {
    fn deserialize<D: Deserializer<'de>>(decoder: D) -> Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Members;
            fn expecting(&self, formatter: &mut std::fmt::Formatter) -> std::fmt::Result {
                formatter.write_str("a Basecamp resource object")
            }
            fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Members, A::Error> {
                let mut members = Vec::new();
                while let Some(field) = map.next_entry()? {
                    members.push(field);
                }
                Ok(Members(members))
            }
        }
        decoder.deserialize_map(ObjectVisitor)
    }
}

impl Record {
    fn read(&mut self, raw: &RawValue, shape: Shape) -> Option<()> {
        use Shape::*;
        if raw.get() == "null" {
            return Some(());
        }
        let fields: Members = serde_json::from_str(raw.get()).ok()?;
        for (name, value) in fields.0 {
            let key = name
                .replace('ſ', "s")
                .replace('K', "k")
                .to_ascii_lowercase();
            let raw = value.get();
            match (key.as_str(), shape) {
                ("dock", ProjectDetails) => read_array(&mut self.dock, raw, Tool)?,
                ("assignees", TodoDetails) => read_array(&mut self.assignees, raw, Identity)?,
                ("completion_subscribers", TodoDetails) => {
                    read_array(&mut self.subscribers, raw, Identity)?
                }
                _ if raw == "null" => {}
                ("id", _) => self.id = serde_json::from_str(raw).ok()?,
                ("name", Project | ProjectDetails | Tool | Person | Enrollment) => {
                    self.name = serde_json::from_str(raw).ok()?
                }
                ("title", TodoList | Message) => self.title = serde_json::from_str(raw).ok()?,
                ("content", Todo | TodoDetails | Message) => {
                    self.content = serde_json::from_str(raw).ok()?
                }
                ("description", TodoDetails | TodoList | ScheduleEntry) => {
                    self.description = serde_json::from_str(raw).ok()?
                }
                ("completed", Todo | TodoDetails) => {
                    self.completed = serde_json::from_str(raw).ok()?
                }
                ("due_on", TodoDetails) => self.due_on = serde_json::from_str(raw).ok()?,
                ("starts_on", TodoDetails) => self.starts_on = serde_json::from_str(raw).ok()?,
                ("email_address", Person | Enrollment) => {
                    self.email_address = serde_json::from_str(raw).ok()?
                }
                ("status", Message | ScheduleEntry | Enrollment) => {
                    self.status = serde_json::from_str(raw).ok()?
                }
                ("summary", ScheduleEntry) => self.summary = serde_json::from_str(raw).ok()?,
                ("starts_at", ScheduleEntry) => self.starts_at = serde_json::from_str(raw).ok()?,
                ("ends_at", ScheduleEntry) => self.ends_at = serde_json::from_str(raw).ok()?,
                ("all_day", ScheduleEntry) => self.all_day = serde_json::from_str(raw).ok()?,
                _ => {}
            }
        }
        Some(())
    }
    fn id(&self, expected: &str) -> Option<String> {
        let value = self.id.to_string();
        (self.id > 0 && (expected.is_empty() || value == expected)).then_some(value)
    }
    fn project(self, expected: &str) -> Option<Project> {
        let id = self.id(expected)?;
        if self.name.is_empty() {
            return None;
        }
        let mut project = Project {
            id,
            name: self.name,
            ..Default::default()
        };
        for tool in self.dock {
            if tool.id <= 0 {
                continue;
            }
            match tool.name.as_str() {
                "todoset" => project.todo_set_id = tool.id.to_string(),
                "message_board" => project.message_board_id = tool.id.to_string(),
                "schedule" => project.schedule_id = tool.id.to_string(),
                _ => {}
            }
        }
        Some(project)
    }
    fn todo(self, expected: &str) -> Option<Todo> {
        if self.content.trim().is_empty() {
            return None;
        }
        Some(Todo {
            id: self.id(expected)?,
            content: self.content,
            completed: self.completed,
            description: self.description,
            due_on: self.due_on,
            starts_on: self.starts_on,
            assignee_ids: ids(&self.assignees)?,
            completion_subscriber_ids: ids(&self.subscribers)?,
        })
    }
    fn person(self, expected: &str) -> Option<Person> {
        if self.name.trim().is_empty() {
            return None;
        }
        Some(Person {
            id: self.id(expected)?,
            name: self.name,
            email_address: self.email_address,
        })
    }
    fn todo_list(self, expected: &str) -> Option<TodoList> {
        if self.title.trim().is_empty() {
            return None;
        }
        Some(TodoList {
            id: self.id(expected)?,
            name: self.title,
            description: self.description,
        })
    }
    fn message(self, expected: &str) -> Option<Message> {
        if self.title.trim().is_empty() || self.status.is_empty() {
            return None;
        }
        Some(Message {
            id: self.id(expected)?,
            subject: self.title,
            content: self.content,
            status: self.status,
        })
    }
    fn schedule_entry(self, expected: &str) -> Option<ScheduleEntry> {
        if self.summary.trim().is_empty()
            || self.summary.len() > 512
            || self.description.len() > 100000
            || instant(&self.starts_at, self.all_day)? > instant(&self.ends_at, self.all_day)?
        {
            return None;
        }
        Some(ScheduleEntry {
            id: self.id(expected)?,
            summary: self.summary,
            description: self.description,
            starts_at: self.starts_at,
            ends_at: self.ends_at,
            all_day: self.all_day,
            status: self.status,
        })
    }
}
fn ids(values: &[Record]) -> Option<Vec<String>> {
    values.iter().map(|record| record.id("")).collect()
}
pub(super) fn instant(value: &str, all_day: bool) -> Option<i128> {
    let wire = if all_day {
        if value.len() != 10 {
            return None;
        }
        Cow::Owned(format!("{value}T00:00:00Z"))
    } else {
        Cow::Borrowed(value)
    };
    Some(
        dex_connectors_sdk::Rfc3339NanoTimestamp::from_wire(&wire)
            .ok()?
            .unix_nanoseconds(),
    )
}
fn read_array(records: &mut Vec<Record>, raw: &str, shape: Shape) -> Option<()> {
    if raw == "null" {
        records.clear();
        return Some(());
    }
    let items: Vec<&RawValue> = serde_json::from_str(raw).ok()?;
    records.resize_with(items.len(), Record::default);
    for (record, item) in records.iter_mut().zip(items) {
        record.read(item, shape)?
    }
    Some(())
}
fn single<O>(
    body: &[u8],
    shape: Shape,
    expected: &str,
    project: fn(Record, &str) -> Option<O>,
) -> Option<O> {
    let wire = provider_json(body);
    let raw: &RawValue = serde_json::from_str(&wire).ok()?;
    let mut record = Record::default();
    record.read(raw, shape)?;
    project(record, expected)
}
fn page<O>(body: &[u8], shape: Shape, project: fn(Record, &str) -> Option<O>) -> Option<Vec<O>> {
    let wire = provider_json(body);
    let items: Vec<&RawValue> = serde_json::from_str(&wire).ok()?;
    items
        .iter()
        .map(|raw| {
            let mut record = Record::default();
            record.read(raw, shape)?;
            project(record, "")
        })
        .collect()
}
pub(super) fn provider_json(body: &[u8]) -> Cow<'_, str> {
    let text = String::from_utf8_lossy(body);
    let bytes = text.as_bytes();
    let mut result = String::new();
    let (mut cursor, mut previous) = (0, 0);
    while let Some(distance) = bytes[cursor..].iter().position(|byte| *byte == b'\\') {
        cursor += distance;
        if let Some(unit) = escape_unit(bytes, cursor) {
            if (0xD800..=0xDBFF).contains(&unit)
                && escape_unit(bytes, cursor + 6)
                    .is_some_and(|next| (0xDC00..=0xDFFF).contains(&next))
            {
                cursor += 12;
                continue;
            }
            if (0xD800..=0xDFFF).contains(&unit) {
                result.push_str(&text[previous..cursor]);
                result.push('\u{FFFD}');
                previous = cursor + 6;
            }
            cursor += 6;
        } else {
            cursor = (cursor + 2).min(bytes.len());
        }
    }
    if previous == 0 {
        text
    } else {
        result.push_str(&text[previous..]);
        Cow::Owned(result)
    }
}
fn escape_unit(bytes: &[u8], offset: usize) -> Option<u16> {
    let escape = bytes.get(offset..offset + 6)?;
    if !escape.starts_with(b"\\u") || !escape[2..].iter().all(u8::is_ascii_hexdigit) {
        return None;
    }
    u16::from_str_radix(std::str::from_utf8(&escape[2..]).ok()?, 16).ok()
}
pub(super) fn list_projects(body: &[u8]) -> Option<ProjectsPage> {
    Some(ProjectsPage {
        projects: page(body, Shape::Project, Record::project)?,
    })
}
pub(super) fn get_project(body: &[u8], expected: &str) -> Option<Project> {
    single(body, Shape::ProjectDetails, expected, Record::project)
}
pub(super) fn list_todos(body: &[u8]) -> Option<TodosPage> {
    Some(TodosPage {
        todos: page(body, Shape::Todo, Record::todo)?,
    })
}
pub(super) fn get_todo(body: &[u8], expected: &str) -> Option<Todo> {
    single(body, Shape::TodoDetails, expected, Record::todo)
}
pub(super) fn list_people(body: &[u8]) -> Option<PeoplePage> {
    Some(PeoplePage {
        people: page(body, Shape::Person, Record::person)?,
    })
}
pub(super) fn get_person(body: &[u8], expected: &str) -> Option<Person> {
    single(body, Shape::Person, expected, Record::person)
}
pub(super) fn list_todo_lists(body: &[u8]) -> Option<TodoListsPage> {
    Some(TodoListsPage {
        todo_lists: page(body, Shape::TodoList, Record::todo_list)?,
    })
}
pub(super) fn get_todo_list(body: &[u8], expected: &str) -> Option<TodoList> {
    single(body, Shape::TodoList, expected, Record::todo_list)
}
pub(super) fn list_messages(body: &[u8]) -> Option<MessagesPage> {
    Some(MessagesPage {
        messages: page(body, Shape::Message, Record::message)?,
    })
}
pub(super) fn get_message(body: &[u8], expected: &str) -> Option<Message> {
    single(body, Shape::Message, expected, Record::message)
}
pub(super) fn list_schedule_entries(body: &[u8]) -> Option<ScheduleEntriesPage> {
    Some(ScheduleEntriesPage {
        entries: page(body, Shape::ScheduleEntry, Record::schedule_entry)?,
    })
}
pub(super) fn get_schedule_entry(body: &[u8], expected: &str) -> Option<ScheduleEntry> {
    single(body, Shape::ScheduleEntry, expected, Record::schedule_entry)
}

pub(super) fn enrollment(body: &[u8], name: &str) -> Option<EnrollmentResult> {
    let mut rows = page(body, Shape::Enrollment, |record, _| {
        if !matches!(record.status.as_str(), "created" | "existing") {
            return None;
        }
        let status = record.status.clone();
        Some(EnrollmentResult {
            person: record.person("")?,
            status,
        })
    })?;
    if rows.len() != 1 {
        return None;
    }
    rows.pop().filter(|row| row.person.name == name)
}
