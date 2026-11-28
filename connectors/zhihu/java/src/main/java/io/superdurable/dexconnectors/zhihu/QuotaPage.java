// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.zhihu;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** API quotas in provider order. */
public final class QuotaPage {
    /** Daily usage and allocation for each visible API. An empty list represents no allocations. */
    public final java.util.List<Quota> quotas;

    /** Restore one quota page from its Dex representation. */
    @JsonCreator
    public QuotaPage(@JsonProperty("quotas") java.util.List<Quota> quotas) {
        this.quotas = quotas;
    }
}
