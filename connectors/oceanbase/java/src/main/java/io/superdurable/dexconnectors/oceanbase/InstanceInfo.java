// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** InstanceInfo contains selected non-secret cluster fields. */
public final class InstanceInfo {
    /** ID is the provider's cluster ID. */
    public final String id;

    /** Name is the cluster display name. */
    public final String name;

    /** State is the provider's cluster state. */
    public final String state;

    /** Region is the cluster deployment region. */
    public final String region;

    /**
     * Restore the declared fields from Dex.
     *
     * @param id ID is the provider's cluster ID.
     * @param name Name is the cluster display name.
     * @param state State is the provider's cluster state.
     * @param region Region is the cluster deployment region.
     */
    @JsonCreator
    public InstanceInfo(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("state") String state,
            @JsonProperty("region") String region) {
        this.id = id;
        this.name = name;
        this.state = state;
        this.region = region;
    }
}
