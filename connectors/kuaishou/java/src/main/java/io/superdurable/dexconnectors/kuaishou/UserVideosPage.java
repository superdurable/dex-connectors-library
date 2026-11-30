// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaishou;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One bounded page of authorized video metadata. */
public final class UserVideosPage {
    /** Videos in provider order. */
    public final List<UserVideo> videos;

    /** Last photo ID in this page, or empty when the page is empty. */
    public final String nextCursor;

    /** Construct a UserVideosPage from its public fields. */
    @JsonCreator
    public UserVideosPage(
            @JsonProperty("videos") List<UserVideo> videos,
            @JsonProperty("nextCursor") String nextCursor) {
        this.videos = videos;
        this.nextCursor = nextCursor;
    }
}
