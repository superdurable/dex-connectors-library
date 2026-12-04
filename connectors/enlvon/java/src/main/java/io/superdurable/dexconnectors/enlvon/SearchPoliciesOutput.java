// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Matching policies in provider order. */
public final class SearchPoliciesOutput {
    /** Bounded matching policies. */
    public final List<PolicyCard> policies;

    /** Construct the value used by Dex. */
    @JsonCreator
    public SearchPoliciesOutput(@JsonProperty("policies") List<PolicyCard> policies) {
        this.policies = Collections.unmodifiableList(new ArrayList<>(policies));
    }
}
