// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xingyapi;

import com.fasterxml.jackson.annotation.*;

/** Managed Enterprise WeChat instance to check. */
public final class GetInstanceOnlineStatusInput {
    /** XingyAPI instance GUID. */
    public final String instanceGUID;

    /** Restore the instance GUID from Dex. */
    @JsonCreator
    public GetInstanceOnlineStatusInput(@JsonProperty("instanceGUID") String instanceGUID) {
        this.instanceGUID = instanceGUID;
    }
}
