// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pgyer;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of uploaded app metadata. */
public final class UploadedAppPage {
    /** apps contains at most 100 items from one Pgyer response. */
    public final List<UploadedApp> apps;

    /** Restore UploadedAppPage from Dex wire fields. */
    @JsonCreator
    public UploadedAppPage(@JsonProperty("apps") List<UploadedApp> apps) {
        this.apps = apps;
    }

    /** Public provider metadata for one uploaded app. */
    public static final class UploadedApp {
        /** appKey identifies the app across versions. */
        public final String appKey;

        /** buildKey identifies this specific uploaded build. */
        public final String buildKey;

        /** name is the app's display name. */
        public final String name;

        /** buildType is 1 for iOS or 2 for Android. */
        public final long buildType;

        /** version is the app's version string. */
        public final String version;

        /** createdAt is Pgyer's upload-time string. */
        public final String createdAt;

        /** Restore UploadedApp from Dex wire fields. */
        @JsonCreator
        public UploadedApp(
                @JsonProperty("appKey") String appKey,
                @JsonProperty("buildKey") String buildKey,
                @JsonProperty("name") String name,
                @JsonProperty("buildType") long buildType,
                @JsonProperty("version") String version,
                @JsonProperty("createdAt") String createdAt) {
            this.appKey = appKey == null ? "" : appKey;
            this.buildKey = buildKey == null ? "" : buildKey;
            this.name = name == null ? "" : name;
            this.buildType = buildType;
            this.version = version == null ? "" : version;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }
}
