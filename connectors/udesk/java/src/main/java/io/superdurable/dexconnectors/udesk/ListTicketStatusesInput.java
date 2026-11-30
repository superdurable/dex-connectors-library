// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.annotation.*;

/** Select all ticket statuses or filter on the provider's enabled flag. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class ListTicketStatusesInput {
    /** A null filter includes both enabled and disabled statuses. */
    public final Boolean enabledOnly;

    /** Select statuses with the given enabled state. Pass null to omit the filter. */
    @JsonCreator
    public ListTicketStatusesInput(@JsonProperty("enabledOnly") Boolean enabledOnly) {
        this.enabledOnly = enabledOnly;
    }
}
