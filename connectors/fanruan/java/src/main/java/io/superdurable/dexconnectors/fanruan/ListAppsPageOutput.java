// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fanruan;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of authorized apps. */
public final class ListAppsPageOutput {
    /** Identifiers and names in provider order. */
    public final List<AppMetadata> apps;

    /** Offset for the next full page, or zero after a partial page. */
    public final long nextSkip;

    /** Restore the ListAppsPageOutput fields from the Dex payload. */
    @JsonCreator
    public ListAppsPageOutput(
            @JsonProperty("apps") List<AppMetadata> apps, @JsonProperty("nextSkip") long nextSkip) {
        this.apps = apps;
        this.nextSkip = nextSkip;
    }

    /** Public metadata for one app. */
    public static final class AppMetadata {
        /** Stable provider identifier. */
        public final String id;

        /** Display name. */
        public final String name;

        /** Restore the AppMetadata fields from the Dex payload. */
        @JsonCreator
        public AppMetadata(@JsonProperty("id") String id, @JsonProperty("name") String name) {
            this.id = id;
            this.name = name;
        }
    }
}
