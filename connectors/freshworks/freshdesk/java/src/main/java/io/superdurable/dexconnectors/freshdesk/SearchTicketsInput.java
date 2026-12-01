// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Filters one page of Freshdesk's ticket search. */
public final class SearchTicketsInput {
    /** Statuses to match, including custom Freshdesk statuses. */
    public final List<Long> statuses;

    /** Priorities from 1 through 4 to match. */
    public final List<Long> priorities;

    /** Tags to match. */
    public final List<String> tags;

    /** UTC calendar date YYYY-MM-DD, or empty. */
    public final String updatedSinceDate;

    /** Optional requester address. */
    public final String requesterEmail;

    /** Page from 1 through 10. Zero selects the first page. */
    public final int page;

    /** Construct the SearchTicketsInput value. */
    @JsonCreator
    public SearchTicketsInput(
            @JsonProperty("statuses") List<Long> statuses,
            @JsonProperty("priorities") List<Long> priorities,
            @JsonProperty("tags") List<String> tags,
            @JsonProperty("updatedSinceDate") String updatedSinceDate,
            @JsonProperty("requesterEmail") String requesterEmail,
            @JsonProperty("page") int page) {
        this.statuses =
                statuses == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(statuses));
        this.priorities =
                priorities == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(priorities));
        this.tags =
                tags == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tags));
        this.updatedSinceDate = updatedSinceDate == null ? "" : updatedSinceDate;
        this.requesterEmail = requesterEmail == null ? "" : requesterEmail;
        this.page = page;
    }
}
