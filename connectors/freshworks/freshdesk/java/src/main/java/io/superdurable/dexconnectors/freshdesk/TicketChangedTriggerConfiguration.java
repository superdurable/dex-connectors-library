// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;

/** Limits deliveries from one Freshdesk ticketChanged binding. */
public final class TicketChangedTriggerConfiguration {
    /** Change kinds that start a Flow. Empty selects both. */
    public final List<TicketChangeKind> changeKinds;

    /** Bind the change kinds. Duplicate or null entries are invalid. */
    @JsonCreator
    public TicketChangedTriggerConfiguration(
            @JsonProperty("changeKinds") List<TicketChangeKind> changeKinds) {
        if (changeKinds == null) changeKinds = Collections.emptyList();
        if (changeKinds.contains(null) || new HashSet<>(changeKinds).size() != changeKinds.size())
            throw new IllegalArgumentException(
                    "Freshdesk ticketChanged repeats or omits a change kind");
        this.changeKinds = Collections.unmodifiableList(new ArrayList<>(changeKinds));
    }

    boolean delivers(TicketChangeKind kind) {
        return changeKinds.isEmpty() || changeKinds.contains(kind);
    }
}
