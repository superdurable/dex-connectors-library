// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

//! Conditional, Go-compatible provider positions for binding and shared-feed polling.

mod document;

use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};

use super::trigger_inbox::{
    TriggerInboxKey, base64_url, compact_go_raw_json, is_inbox_identifier, is_valid_inbox_name,
};
use super::{LoadedProject, ObjectStore, ProjectConfigError, ProjectConfigResult, Scope};

pub use document::{decode_poll_cursor_document, encode_poll_cursor_document};

/// Largest UTF-8 token accepted in a poll cursor, in bytes.
pub const MAX_POLL_CURSOR_TOKEN_BYTES: usize = 64 << 10;
/// Maximum number of items in a committed keyed snapshot.
pub const MAX_KEYED_SNAPSHOT_ENTRIES: usize = 100_000;

/// Committed position of one provider feed. A seed and every subsequent commit are counted.
#[derive(Clone, Default, PartialEq, Eq)]
pub struct PollCursorState {
    /// Opaque provider position, at most 64 KiB in UTF-8.
    pub token: String,
    /// Optional item snapshot committed atomically with the token.
    pub snapshot: Option<KeyedSnapshot>,
    /// Unix milliseconds of the latest seed.
    pub seeded_at_unix_ms: i64,
    /// Unix milliseconds of this commit.
    pub committed_at_unix_ms: i64,
    /// Number of commits, including seeds.
    pub commit_count: i64,
    /// Number of reseeds after the provider rejected a prior position.
    pub reset_count: i64,
    /// Unix milliseconds of the latest reset, absent until the first reset.
    pub last_reset_at_unix_ms: Option<i64>,
}

impl PollCursorState {
    /// Checks the token size, counters and snapshot before persistence.
    ///
    /// # Errors
    ///
    /// Returns a size error for an oversized token or snapshot, or a validation error for invalid state.
    pub fn validate(&self) -> ProjectConfigResult<()> {
        if self.token.len() > MAX_POLL_CURSOR_TOKEN_BYTES {
            return Err(ProjectConfigError::PollCursorTooLarge);
        }
        if self.commit_count < 0 || self.reset_count < 0 {
            return Err(ProjectConfigError::invalid(
                "poll cursor counters must not be negative",
            ));
        }
        if let Some(snapshot) = &self.snapshot {
            snapshot.validate()?;
        }
        Ok(())
    }
}

/// Bounded snapshot in ascending UTF-8 byte order by unique key.
#[derive(Clone, Default, PartialEq, Eq)]
pub struct KeyedSnapshot {
    /// Provider items in their committed order.
    pub entries: Vec<KeyedSnapshotEntry>,
}

impl KeyedSnapshot {
    /// Checks item count, ordering, key and hash formats, counters, and optional JSON values.
    ///
    /// # Errors
    ///
    /// Returns a size error for excess entries or a validation error for invalid content.
    pub fn validate(&self) -> ProjectConfigResult<()> {
        if self.entries.len() > MAX_KEYED_SNAPSHOT_ENTRIES {
            return Err(ProjectConfigError::PollCursorTooLarge);
        }
        let mut previous: &str = "";
        for entry in &self.entries {
            if entry.key.is_empty() || entry.key.len() > 1024 || previous >= entry.key.as_str() {
                return Err(ProjectConfigError::invalid(
                    "snapshot keys must be unique, sorted and 1 to 1024 bytes",
                ));
            }
            if !(16..=64).contains(&entry.hash.len())
                || !entry
                    .hash
                    .bytes()
                    .all(|byte| byte.is_ascii_digit() || (b'a'..=b'f').contains(&byte))
            {
                return Err(ProjectConfigError::invalid(
                    "snapshot hash must be lowercase hex of 16 to 64 characters",
                ));
            }
            if entry.seen < 0 {
                return Err(ProjectConfigError::invalid(
                    "snapshot seen counter must not be negative",
                ));
            }
            if let Some(raw) = &entry.value
                && compact_go_raw_json(raw)? == b"null"
            {
                return Err(ProjectConfigError::invalid("snapshot value cannot be null"));
            }
            previous = &entry.key;
        }
        Ok(())
    }
}

/// One provider item retained in the poll cursor.
#[derive(Clone, Default, PartialEq, Eq)]
pub struct KeyedSnapshotEntry {
    /// Nonempty provider key, at most one KiB.
    pub key: String,
    /// Content hash of 16 to 64 lowercase hex characters.
    pub hash: String,
    /// Commit count at which the item was most recently observed.
    pub seen: i64,
    /// Optional raw JSON value. A stored value must be valid JSON other than null.
    pub value: Option<Vec<u8>>,
}

/// Stable identity shared by every binding that polls one connection's provider feed.
pub struct PollFeedKey {
    /// Manifest connector ID.
    pub connector_id: String,
    /// Application-declared connection name.
    pub connection_name: String,
    /// Lower camel case provider feed name.
    pub feed_name: String,
}

/// Position and opaque ETag from the same object read.
#[derive(Default)]
pub struct PollCursorRecord {
    /// Unseeded heads have no state.
    pub state: Option<PollCursorState>,
    /// Compare-and-swap precondition. An absent head has an empty revision.
    pub revision: String,
}

/// One binding or shared feed's persisted cursor. Concurrent writers are ordered by the object store.
pub struct PollCursorStore {
    objects: Arc<dyn ObjectStore>,
    key: String,
    head_exists: AtomicBool,
}

impl PollCursorStore {
    /// Bind one Trigger cursor without performing storage I/O.
    ///
    /// # Errors
    ///
    /// Returns a validation error for an invalid scope or binding identity.
    pub fn new(
        objects: Arc<dyn ObjectStore>,
        scope: &Scope,
        binding: &TriggerInboxKey,
    ) -> ProjectConfigResult<Self> {
        binding.validate()?;
        let key = format!(
            "{}/poll-cursors/{}/{}/{}/{}/head",
            scope.prefix()?,
            binding.connector_id,
            base64_url(&binding.connection_name),
            binding.trigger_name,
            base64_url(&binding.binding_name)
        );
        Ok(Self {
            objects,
            key,
            head_exists: AtomicBool::new(false),
        })
    }

    /// Bind one shared feed cursor without performing storage I/O.
    ///
    /// # Errors
    ///
    /// Returns a validation error for an invalid scope, connector, connection or feed.
    pub fn for_feed(
        objects: Arc<dyn ObjectStore>,
        scope: &Scope,
        feed: &PollFeedKey,
    ) -> ProjectConfigResult<Self> {
        let prefix = scope.prefix()?;
        if !is_inbox_identifier(&feed.connector_id, true)
            || !is_inbox_identifier(&feed.feed_name, false)
            || !is_valid_inbox_name(&feed.connection_name)
        {
            return Err(ProjectConfigError::invalid("invalid poll feed identity"));
        }
        let key = format!(
            "{prefix}/poll-feeds/{}/{}/{}/head",
            feed.connector_id,
            base64_url(&feed.connection_name),
            feed.feed_name
        );
        Ok(Self {
            objects,
            key,
            head_exists: AtomicBool::new(false),
        })
    }

    /// Returns the project-relative object key, including its scope prefix.
    pub fn key(&self) -> &str {
        &self.key
    }

    /// Read the current position, creating the unseeded head on first use.
    ///
    /// # Errors
    ///
    /// Returns a storage failure or `PollCursorDocumentInvalid` for corrupt or unversioned data.
    pub fn read_poll_cursor(&self) -> ProjectConfigResult<PollCursorRecord> {
        if !self.head_exists.load(Ordering::Acquire) {
            match self
                .objects
                .create_object(&self.key, &encode_poll_cursor_document(None)?)
            {
                Ok(_) | Err(ProjectConfigError::ObjectConflict(_)) => {
                    self.head_exists.store(true, Ordering::Release)
                }
                Err(ProjectConfigError::OutcomeUnknown(_)) => {}
                Err(error) => return Err(error),
            }
        }
        let object = match self.objects.read_object(&self.key, "") {
            Ok(object) => object,
            Err(ProjectConfigError::ObjectNotFound) => return Ok(PollCursorRecord::default()),
            Err(error) => return Err(error),
        };
        let state = decode_poll_cursor_document(&object.contents)?;
        if object.etag.is_empty() {
            return Err(ProjectConfigError::PollCursorDocumentInvalid);
        }
        self.head_exists.store(true, Ordering::Release);
        Ok(PollCursorRecord {
            state,
            revision: object.etag,
        })
    }

    /// Commit a position at the observed revision. An empty revision uses create-only storage.
    ///
    /// # Errors
    ///
    /// An ambiguous write is read back once. Different bytes yield a conflict. A failed read preserves the unknown outcome.
    pub fn replace_poll_cursor(
        &self,
        expected_revision: &str,
        state: PollCursorState,
    ) -> ProjectConfigResult<PollCursorRecord> {
        let contents = encode_poll_cursor_document(Some(&state))?;
        let write = if expected_revision.is_empty() {
            self.objects.create_object(&self.key, &contents)
        } else {
            self.objects
                .compare_and_swap_object(&self.key, expected_revision, &contents)
        };
        let written = match write {
            Err(error @ ProjectConfigError::OutcomeUnknown(_)) => {
                let observed = self.objects.read_object(&self.key, "").map_err(|_| error)?;
                if observed.contents != contents {
                    return Err(ProjectConfigError::ObjectConflict(
                        "poll cursor write could not be confirmed".into(),
                    ));
                }
                observed
            }
            result => result?,
        };
        self.head_exists.store(true, Ordering::Release);
        Ok(PollCursorRecord {
            state: Some(state),
            revision: written.etag,
        })
    }
}

impl LoadedProject {
    /// Bind the cursor for one configured Trigger binding using this project's storage and scope.
    ///
    /// # Errors
    ///
    /// Returns a validation error for an invalid key or scope.
    pub fn poll_cursor_store(&self, key: &TriggerInboxKey) -> ProjectConfigResult<PollCursorStore> {
        PollCursorStore::new(
            self.connections().objects().clone(),
            &self.configuration().scope,
            key,
        )
    }

    /// Bind a cursor shared by multiple Trigger bindings on the same connection.
    ///
    /// # Errors
    ///
    /// Returns a validation error for an invalid key or scope.
    pub fn poll_feed_cursor_store(
        &self,
        key: &PollFeedKey,
    ) -> ProjectConfigResult<PollCursorStore> {
        PollCursorStore::for_feed(
            self.connections().objects().clone(),
            &self.configuration().scope,
            key,
        )
    }
}
