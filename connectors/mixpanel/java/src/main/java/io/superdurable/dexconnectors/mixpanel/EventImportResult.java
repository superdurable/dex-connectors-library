// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** EventImportResult confirms Mixpanel accepted one event for ingestion. */
public final class EventImportResult {
    /** Imported means the strict import response accepted the single event. */
    public final boolean imported;

    /** Construct the EventImportResult wire value. */
    @JsonCreator
    public EventImportResult(@JsonProperty("imported") boolean imported) {
        this.imported = imported;
    }
}
