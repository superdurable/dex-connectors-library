// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** One page of messages ordered by received time, newest first. */
public final class SearchMessagesOutput {
    /** Mail folder ID or resolved well-known name. */
    public final String folder;
    /** The page of summaries. Failed searches carry null. */
    public final List<MessageSummary> messages;
    /** Whether the next page is available. */
    public final boolean hasMore;
    /** Opaque continuation, omitted on the last page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextPageCursor;

    /**
     * Construct the response value.
     *
     * @param folder Mail folder ID or resolved well-known name.
     * @param messages The page of summaries. Failed searches carry null.
     * @param hasMore Whether the next page is available.
     * @param nextPageCursor Opaque continuation, omitted on the last page.
     */
    @JsonCreator
    public SearchMessagesOutput(
            @JsonProperty("folder") String folder,
            @JsonProperty("messages") List<MessageSummary> messages,
            @JsonProperty("hasMore") boolean hasMore,
            @JsonProperty("nextPageCursor") String nextPageCursor) {
        this.folder = folder;
        this.messages = MessageResults.immutableList(messages);
        this.hasMore = hasMore;
        this.nextPageCursor = nextPageCursor;
    }
}
