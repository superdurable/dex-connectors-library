// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.minimax;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Model groups in provider order. */
public final class GetTokenPlanRemainsOutput {
    /** Provider-reported model groups, in response order. */
    public final java.util.List<TokenPlanModelGroup> modelGroups;

    /** Restore one plan response from its Dex representation. */
    @JsonCreator
    public GetTokenPlanRemainsOutput(
            @JsonProperty("modelGroups") java.util.List<TokenPlanModelGroup> modelGroups) {
        this.modelGroups = modelGroups;
    }
}
