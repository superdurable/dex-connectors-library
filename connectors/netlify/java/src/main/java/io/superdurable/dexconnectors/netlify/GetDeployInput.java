// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetDeployInput identifies one deploy within a Netlify site. */
public final class GetDeployInput {
    /** SiteID is the Project ID or accepted site domain. */
    @JsonProperty("siteId")
    public final String siteId;

    /** DeployID is the deploy identifier from a deploy listing. */
    @JsonProperty("deployId")
    public final String deployId;

    /** Construct the GetDeployInput value. */
    @JsonCreator
    public GetDeployInput(
            @JsonProperty("siteId") String siteId, @JsonProperty("deployId") String deployId) {
        this.siteId = siteId == null ? "" : siteId;
        this.deployId = deployId == null ? "" : deployId;
    }
}
