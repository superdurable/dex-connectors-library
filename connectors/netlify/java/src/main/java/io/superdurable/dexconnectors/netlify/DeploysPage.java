// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** DeploysPage contains the returned deploys. */
public final class DeploysPage {
    /** Deploys contains one provider page, possibly empty. */
    @JsonProperty("deploys")
    public final List<Deploy> deploys;

    /** Construct the DeploysPage value. */
    @JsonCreator
    public DeploysPage(@JsonProperty("deploys") List<Deploy> deploys) {
        this.deploys =
                deploys == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(deploys));
    }
}
