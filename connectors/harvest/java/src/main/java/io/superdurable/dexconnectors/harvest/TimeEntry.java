// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** TimeEntry is a tracked-time record with its project identity. */
public final class TimeEntry {
    /** ID is the provider-assigned resource identity. */
    public final long id;

    /** Project identifies the time entry's Harvest project. */
    public final TimeEntryProject project;

    /** Hours is the tracked duration in decimal hours. */
    public final double hours;

    /** SpentDate is the tracked calendar day in YYYY-MM-DD format. */
    public final String spentDate;

    /** Construct the Harvest TimeEntry value. */
    @JsonCreator
    public TimeEntry(
            @JsonProperty("id") long id,
            @JsonProperty("project") TimeEntryProject project,
            @JsonProperty("hours") double hours,
            @JsonProperty("spentDate") String spentDate) {
        this.id = id;
        this.project = project == null ? new TimeEntryProject(0) : project;
        this.hours = hours;
        this.spentDate = spentDate == null ? "" : spentDate;
    }
}
