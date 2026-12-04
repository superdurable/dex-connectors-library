// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Total indexed matches and the first five assets in provider order. */
public final class SearchDomainAssetsOutput {
    /** Provider-reported total. */
    public final long total;
    /** Assets from the first page. */
    public final List<DomainAsset> assets;

    /**
     * Create the SearchDomainAssetsOutput value.
     *
     * @param total Provider-reported total.
     * @param assets Assets from the first page.
     */
    @JsonCreator
    public SearchDomainAssetsOutput(
            @JsonProperty("total") long total,
            @JsonProperty("assets") List<DomainAsset> assets) {
        this.total = total;
        this.assets = assets == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(assets));
    }
}
