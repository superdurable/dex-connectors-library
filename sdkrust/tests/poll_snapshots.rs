// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Keyed listings and delta-feed changes used by provider polling sources.

use dex_connectors_sdk::pollingtrigger::{
    KeyedSnapshotOptions, apply_keyed_snapshot_changes, diff_keyed_snapshot,
};
use dex_connectors_sdk::projectconfig::ProjectConfigError;
use dex_connectors_sdk::projectconfig::poll_cursor::{
    KeyedSnapshot, KeyedSnapshotEntry, MAX_KEYED_SNAPSHOT_ENTRIES,
};

fn entry(key: &str, hash: u64, seen: i64) -> KeyedSnapshotEntry {
    KeyedSnapshotEntry {
        key: key.into(),
        hash: format!("{hash:016x}"),
        seen,
        value: Some(hash.to_string().into_bytes()),
    }
}

#[test]
fn full_listings_preserve_seen_only_for_unchanged_hashes() {
    let previous = KeyedSnapshot {
        entries: vec![
            entry("b", 1, 3),
            entry("c", 2, 4),
            entry("d", 3, 5),
            entry("f", 4, 6),
        ],
    };
    let items = vec![
        entry("e", 5, 77),
        entry("c", 6, 66),
        entry("a", 7, 55),
        entry("d", 3, 44),
    ];
    let options = KeyedSnapshotOptions {
        keep_values: true,
        ..Default::default()
    };
    let diff = diff_keyed_snapshot(Some(&previous), &items, options).expect("full listing");
    assert!(diff.added == [entry("a", 7, 0), entry("e", 5, 0)]);
    assert_eq!(diff.changed.len(), 1);
    assert!(diff.changed[0].previous == entry("c", 2, 4));
    assert!(diff.changed[0].current == entry("c", 6, 0));
    assert!(diff.removed == [entry("b", 1, 3), entry("f", 4, 6)]);
    assert!(
        diff.next.entries
            == [
                entry("a", 7, 0),
                entry("c", 6, 0),
                entry("d", 3, 5),
                entry("e", 5, 0)
            ]
    );
    let empty = diff_keyed_snapshot(Some(&previous), &[] as &[KeyedSnapshotEntry], options)
        .expect("empty listing");
    assert!(empty.removed == previous.entries);
    assert!(empty.next.entries.is_empty());
}

#[test]
fn full_and_partial_listings_validate_retained_values_keys_and_capacity() {
    let mut invalid_value = entry("a", 1, 5);
    invalid_value.value = Some(b"private invalid json".to_vec());
    let items = [invalid_value];
    let diff = diff_keyed_snapshot(None, &items, Default::default()).expect("unused value");
    assert_eq!(diff.added[0].value, None);
    let kept = KeyedSnapshotOptions {
        keep_values: true,
        ..Default::default()
    };
    assert!(diff_keyed_snapshot(None, &items, kept).is_err());
    let mut bad_hash = entry("a", 1, 5);
    bad_hash.hash = "Z".repeat(16);
    for invalid in [
        vec![bad_hash],
        vec![entry("", 1, 0)],
        vec![entry(&"a".repeat(1025), 1, 0)],
        vec![entry("a", 1, 2), entry("a", 2, 3)],
    ] {
        assert!(diff_keyed_snapshot(None, &invalid, kept).is_err());
        assert!(apply_keyed_snapshot_changes(None, &invalid, &[], kept).is_err());
    }
    let too_many = [entry("a", 1, 0), entry("b", 2, 0)];
    let bounded = KeyedSnapshotOptions {
        max_entries: 1,
        ..Default::default()
    };
    assert!(matches!(
        diff_keyed_snapshot(None, &too_many, bounded),
        Err(ProjectConfigError::PollCursorTooLarge)
    ));
    assert!(matches!(
        apply_keyed_snapshot_changes(None, &too_many, &[], bounded),
        Err(ProjectConfigError::PollCursorTooLarge)
    ));
    assert!(
        diff_keyed_snapshot(
            None,
            &items,
            KeyedSnapshotOptions {
                max_entries: MAX_KEYED_SNAPSHOT_ENTRIES + 1,
                ..Default::default()
            }
        )
        .is_err()
    );
    assert!(
        diff_keyed_snapshot(
            None,
            &items,
            KeyedSnapshotOptions {
                evict_least_recently_seen: true,
                ..Default::default()
            }
        )
        .is_err()
    );
}

#[test]
fn deltas_remove_before_upsert_and_evict_by_recency_then_key() {
    let previous = KeyedSnapshot {
        entries: vec![
            entry("a", 1, i64::MAX),
            entry("b", 1, 4),
            entry("d", 1, 5),
            entry("e", 1, 8),
            entry("z", 1, 0),
        ],
    };
    let before = previous.clone();
    let items = [entry("c", 2, 44), entry("b", 3, 55)];
    let removed = ["b".into(), "e".into(), "missing".into()];
    let options = KeyedSnapshotOptions {
        max_entries: 3,
        keep_values: true,
        evict_least_recently_seen: true,
    };
    let result =
        apply_keyed_snapshot_changes(Some(&previous), &items, &removed, options).expect("delta");
    assert!(result.entries == [entry("a", 1, i64::MAX), entry("b", 3, 0), entry("c", 2, 0)]);
    assert!(previous == before);
    let retain = apply_keyed_snapshot_changes(
        Some(&previous),
        &items,
        &removed,
        KeyedSnapshotOptions {
            max_entries: 5,
            ..options
        },
    )
    .expect("larger delta");
    assert!(
        retain.entries
            == [
                entry("a", 1, i64::MAX),
                entry("b", 3, 0),
                entry("c", 2, 0),
                entry("d", 1, 5),
                entry("z", 1, 0)
            ]
    );
}
