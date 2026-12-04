// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Full-listing differences and bounded delta feeds for poll Trigger cursors.

use crate::projectconfig::poll_cursor::{
    KeyedSnapshot, KeyedSnapshotEntry, MAX_KEYED_SNAPSHOT_ENTRIES,
};
use crate::projectconfig::{ProjectConfigError, ProjectConfigResult};
use std::cmp::Reverse;
use std::collections::BTreeMap;

/// Maximum retained items when a source leaves `max_entries` at zero.
pub const DEFAULT_KEYED_SNAPSHOT_ENTRIES: usize = 10_000;

/// Selects a snapshot bound, optional provider values and delta-feed eviction.
#[derive(Clone, Copy, Default)]
pub struct KeyedSnapshotOptions {
    /// Zero selects 10,000; the storage maximum is 100,000.
    pub max_entries: usize,
    /// Retain each item's optional raw JSON value for change reporting.
    pub keep_values: bool,
    /// Delta feeds may retain the most recently seen items when space runs out.
    pub evict_least_recently_seen: bool,
}

impl KeyedSnapshotOptions {
    fn entry_limit(&self) -> ProjectConfigResult<usize> {
        match self.max_entries {
            0 => Ok(DEFAULT_KEYED_SNAPSHOT_ENTRIES),
            limit if limit <= MAX_KEYED_SNAPSHOT_ENTRIES => Ok(limit),
            _ => Err(ProjectConfigError::invalid(
                "snapshot entry limit exceeds the storage maximum",
            )),
        }
    }
}

/// A provider item with a stable key and a hash of the content relevant to the Trigger.
pub trait KeyedItem {
    /// Provider identity, 1 to 1024 UTF-8 bytes.
    fn snapshot_key(&self) -> &str;
    /// Content hash as 16 to 64 lowercase hex digits.
    fn snapshot_hash(&self) -> &str;
    /// Optional non-null JSON, requested only when the source retains values.
    fn snapshot_value(&self) -> Option<&[u8]> {
        None
    }
}

impl KeyedItem for KeyedSnapshotEntry {
    fn snapshot_key(&self) -> &str {
        &self.key
    }
    fn snapshot_hash(&self) -> &str {
        &self.hash
    }
    fn snapshot_value(&self) -> Option<&[u8]> {
        self.value.as_deref()
    }
}

/// One existing item whose content hash changed.
pub struct KeyedSnapshotChange {
    /// Last committed entry.
    pub previous: KeyedSnapshotEntry,
    /// Newly listed entry, with a zero seen counter until commit.
    pub current: KeyedSnapshotEntry,
}

/// Result of comparing a full provider listing with its last committed snapshot.
#[derive(Default)]
pub struct KeyedSnapshotDiff {
    /// Newly observed items, sorted by key.
    pub added: Vec<KeyedSnapshotEntry>,
    /// Replacements, sorted by key.
    pub changed: Vec<KeyedSnapshotChange>,
    /// Previously observed items absent from the listing, sorted by key.
    pub removed: Vec<KeyedSnapshotEntry>,
    /// Position to commit with the page after its events have been recorded.
    pub next: KeyedSnapshot,
}

/// Compare a complete listing in any order. Equal hashes retain their prior seen counter.
///
/// # Errors
///
/// Rejects invalid entries, duplicate keys, oversized listings and eviction in full-list mode.
pub fn diff_keyed_snapshot<I: KeyedItem>(
    previous: Option<&KeyedSnapshot>,
    items: &[I],
    options: KeyedSnapshotOptions,
) -> ProjectConfigResult<KeyedSnapshotDiff> {
    let limit = options.entry_limit()?;
    if options.evict_least_recently_seen {
        return Err(ProjectConfigError::invalid(
            "full listing snapshots cannot evict items",
        ));
    }
    if items.len() > limit {
        return Err(ProjectConfigError::PollCursorTooLarge);
    }
    let mut next = listed_snapshot(items, options.keep_values)?;
    let mut stored = previous
        .into_iter()
        .flat_map(|s| s.entries.iter())
        .peekable();
    let mut diff = KeyedSnapshotDiff::default();
    for current in &mut next.entries {
        while let Some(entry) = stored.next_if(|entry| entry.key < current.key) {
            diff.removed.push(entry.clone());
        }
        match stored.next_if(|entry| entry.key == current.key) {
            None => diff.added.push(current.clone()),
            Some(previous) if previous.hash == current.hash => current.seen = previous.seen,
            Some(previous) => diff.changed.push(KeyedSnapshotChange {
                previous: previous.clone(),
                current: current.clone(),
            }),
        }
    }
    diff.removed.extend(stored.cloned());
    diff.next = next;
    Ok(diff)
}

/// Apply removals followed by upserts from a partial provider page. A simultaneous upsert wins.
///
/// New or updated entries have seen zero, meaning the current commit. Optional eviction keeps the
/// highest seen counters, with zero as the newest and smaller keys winning ties.
///
/// # Errors
///
/// Rejects invalid or duplicate upserts and excess items when eviction is disabled.
pub fn apply_keyed_snapshot_changes<I: KeyedItem>(
    previous: Option<&KeyedSnapshot>,
    upserted: &[I],
    removed_keys: &[String],
    options: KeyedSnapshotOptions,
) -> ProjectConfigResult<KeyedSnapshot> {
    let limit = options.entry_limit()?;
    let changes = listed_snapshot(upserted, options.keep_values)?;
    let mut by_key: BTreeMap<&str, &KeyedSnapshotEntry> = previous
        .into_iter()
        .flat_map(|snapshot| snapshot.entries.iter())
        .map(|entry| (entry.key.as_str(), entry))
        .collect();
    for key in removed_keys {
        by_key.remove(key.as_str());
    }
    by_key.extend(
        changes
            .entries
            .iter()
            .map(|entry| (entry.key.as_str(), entry)),
    );
    let mut entries: Vec<_> = by_key.into_values().collect();
    if entries.len() > limit {
        if !options.evict_least_recently_seen {
            return Err(ProjectConfigError::PollCursorTooLarge);
        }
        entries.sort_unstable_by(|a, b| {
            let recency =
                |e: &KeyedSnapshotEntry| Reverse(if e.seen == 0 { i64::MAX } else { e.seen });
            recency(a).cmp(&recency(b)).then_with(|| a.key.cmp(&b.key))
        });
        entries.truncate(limit);
        entries.sort_unstable_by(|a, b| a.key.cmp(&b.key));
    }
    Ok(KeyedSnapshot {
        entries: entries.into_iter().cloned().collect(),
    })
}

fn listed_snapshot<I: KeyedItem>(
    items: &[I],
    keep_values: bool,
) -> ProjectConfigResult<KeyedSnapshot> {
    if items.len() > MAX_KEYED_SNAPSHOT_ENTRIES {
        return Err(ProjectConfigError::PollCursorTooLarge);
    }
    let mut entries: Vec<_> = items
        .iter()
        .map(|item| KeyedSnapshotEntry {
            key: item.snapshot_key().to_owned(),
            hash: item.snapshot_hash().to_owned(),
            seen: 0,
            value: if keep_values {
                item.snapshot_value().map(<[u8]>::to_vec)
            } else {
                None
            },
        })
        .collect();
    entries.sort_unstable_by(|a, b| a.key.cmp(&b.key));
    let snapshot = KeyedSnapshot { entries };
    snapshot.validate()?;
    Ok(snapshot)
}
