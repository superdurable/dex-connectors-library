// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Selected Freshdesk ticket fields. Status and priority retain provider integers. */
public final class Ticket {
    /** The ticket ID. */
    public final long id;

    /** Subject of the ticket. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String subject;

    /** Plain-text description, omitted from search results. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** Whether the description was truncated. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isDescriptionTruncated;

    /** Freshdesk integer status. */
    public final long status;

    /** Freshdesk integer priority. */
    public final long priority;

    /** Freshdesk channel that created the ticket. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long source;

    /** Account-defined ticket type. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String type;

    /** Requesting contact ID. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long requesterId;

    /** Assigned agent ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long responderId;

    /** Assigned group ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long groupId;

    /** Requester's company ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long companyId;

    /** Product ID, or zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long productId;

    /** Ticket tags when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> tags;

    /** Whether the ticket was escalated. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isEscalated;

    /** Whether the ticket was marked as spam. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isSpam;

    /** Creation time in UTC. */
    public final String createdAt;

    /** Last update time in UTC. */
    public final String updatedAt;

    /** Resolution deadline in UTC, if supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dueBy;

    /** First response deadline in UTC, if supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String firstResponseDueBy;

    /** Construct the Ticket value. */
    @JsonCreator
    public Ticket(
            @JsonProperty("id") long id,
            @JsonProperty("subject") String subject,
            @JsonProperty("description") String description,
            @JsonProperty("isDescriptionTruncated") boolean isDescriptionTruncated,
            @JsonProperty("status") long status,
            @JsonProperty("priority") long priority,
            @JsonProperty("source") long source,
            @JsonProperty("type") String type,
            @JsonProperty("requesterId") long requesterId,
            @JsonProperty("responderId") long responderId,
            @JsonProperty("groupId") long groupId,
            @JsonProperty("companyId") long companyId,
            @JsonProperty("productId") long productId,
            @JsonProperty("tags") List<String> tags,
            @JsonProperty("isEscalated") boolean isEscalated,
            @JsonProperty("isSpam") boolean isSpam,
            @JsonProperty("createdAt") String createdAt,
            @JsonProperty("updatedAt") String updatedAt,
            @JsonProperty("dueBy") String dueBy,
            @JsonProperty("firstResponseDueBy") String firstResponseDueBy) {
        this.id = id;
        this.subject = subject;
        this.description = description;
        this.isDescriptionTruncated = isDescriptionTruncated;
        this.status = status;
        this.priority = priority;
        this.source = source;
        this.type = type;
        this.requesterId = requesterId;
        this.responderId = responderId;
        this.groupId = groupId;
        this.companyId = companyId;
        this.productId = productId;
        this.tags =
                tags == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tags));
        this.isEscalated = isEscalated;
        this.isSpam = isSpam;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.dueBy = dueBy;
        this.firstResponseDueBy = firstResponseDueBy;
    }
}
