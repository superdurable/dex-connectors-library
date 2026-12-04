// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.hootsuite;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Up to 100 scheduled posts with a continuation cursor. */
public final class ScheduledPostsPage {
    /** Scheduled posts in provider order. */
    public final List<ScheduledPost> posts;

    /** Opaque next-page cursor, or blank on the last page. */
    public final String nextCursor;

    /** Construct the ScheduledPostsPage value. */
    @JsonCreator
    public ScheduledPostsPage(
            @JsonProperty("posts") List<ScheduledPost> posts,
            @JsonProperty("nextCursor") String nextCursor) {
        this.posts =
                posts == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(posts));
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
