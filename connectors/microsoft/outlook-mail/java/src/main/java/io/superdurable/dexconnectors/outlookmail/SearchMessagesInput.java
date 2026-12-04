// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Optional filters for a page of messages in a single mailbox folder. */
public final class SearchMessagesInput {
    /** Mail folder ID or a well-known name such as inbox. Blank selects Inbox. */
    public final String folder;
    /** Bare sender email address, or blank for every sender. */
    public final String from;
    /** Subject substring, or blank for every subject. */
    public final String subjectContains;
    /** Inclusive RFC 3339 lower bound, truncated to seconds. Null selects the default lower bound. */
    public final String receivedAfter;
    /** Exclusive RFC 3339 upper bound, truncated to seconds. Null means no upper bound. */
    public final String receivedBefore;
    /** Whether to include only unread messages. */
    public final boolean isUnread;
    /** Page size from one to 50. Zero selects the default of ten. */
    public final int limit;
    /** Continuation from an earlier result. When present, filters and page size are ignored. */
    public final String pageCursor;

    /**
     * Construct the folder, filters, and pagination options for a message search.
     *
     * @param folder Mail folder ID or well-known name. Blank selects Inbox.
     * @param from Bare sender address. Blank matches every sender.
     * @param subjectContains Subject substring. Blank matches every subject.
     * @param receivedAfter Inclusive RFC 3339 lower bound. Null selects the default lower bound.
     * @param receivedBefore Exclusive RFC 3339 upper bound. Null means no upper bound.
     * @param isUnread Whether to return only unread messages.
     * @param limit Page size from one to 50. Zero selects the default.
     * @param pageCursor An earlier result's continuation. Blank starts a new search.
     */
    @JsonCreator
    public SearchMessagesInput(
            @JsonProperty("folder") String folder,
            @JsonProperty("from") String from,
            @JsonProperty("subjectContains") String subjectContains,
            @JsonProperty("receivedAfter") String receivedAfter,
            @JsonProperty("receivedBefore") String receivedBefore,
            @JsonProperty("isUnread") boolean isUnread,
            @JsonProperty("limit") int limit,
            @JsonProperty("pageCursor") String pageCursor) {
        this.folder = folder == null ? "" : folder;
        this.from = from == null ? "" : from;
        this.subjectContains = subjectContains == null ? "" : subjectContains;
        this.receivedAfter = receivedAfter;
        this.receivedBefore = receivedBefore;
        this.isUnread = isUnread;
        this.limit = limit;
        this.pageCursor = pageCursor == null ? "" : pageCursor;
    }
}
