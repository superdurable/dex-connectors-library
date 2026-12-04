// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.annotation.*;

/** Public metadata for one project accessible to the Huawei Cloud IAM user. */
public final class AccessibleProject {
    /** Stable IAM project identifier. */
    public final String id;

    /** Project display name. */
    public final String name;

    /** Whether IAM reports the project as enabled. */
    public final boolean enabled;

    /** Identifier of the project owner’s domain. */
    public final String domainId;

    /** Construct a project summary from the four public fields. */
    @JsonCreator
    public AccessibleProject(
            @JsonProperty("id") String id,
            @JsonProperty("name") String name,
            @JsonProperty("enabled") boolean enabled,
            @JsonProperty("domainId") String domainId) {
        this.id = id;
        this.name = name;
        this.enabled = enabled;
        this.domainId = domainId;
    }
}
