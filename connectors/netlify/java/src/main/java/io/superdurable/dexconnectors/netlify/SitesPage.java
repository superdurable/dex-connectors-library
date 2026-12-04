// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.netlify;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** SitesPage contains the returned sites. */
public final class SitesPage {
    /** Sites contains one provider page, possibly empty. */
    @JsonProperty("sites")
    public final List<Site> sites;

    /** Construct the SitesPage value. */
    @JsonCreator
    public SitesPage(@JsonProperty("sites") List<Site> sites) {
        this.sites =
                sites == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(sites));
    }
}
