// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A card to create in one Trello list. */
public final class CreateCardInput {
    /** Destination list ID. */
    public final String listId;

    /** One-line card name, up to 16,384 characters. */
    public final String name;

    /** Optional plain-text description, up to 16,384 characters. */
    public final String description;

    /** Optional due time. */
    public final Rfc3339NanoTimestamp due;

    /** Up to fifty label IDs from the destination board. */
    public final List<String> labelIds;

    /** Up to fifty member IDs from the board. */
    public final List<String> memberIds;

    /** Top, bottom, or a positive number. Blank lets Trello choose. */
    public final String position;

    /** Construct a CreateCardInput from its wire fields. */
    @JsonCreator
    public CreateCardInput(
            @JsonProperty("listId") String listId,
            @JsonProperty("name") String name,
            @JsonProperty("description") String description,
            @JsonProperty("due") Rfc3339NanoTimestamp due,
            @JsonProperty("labelIds") List<String> labelIds,
            @JsonProperty("memberIds") List<String> memberIds,
            @JsonProperty("position") String position) {
        this.listId = listId == null ? "" : listId;
        this.name = name == null ? "" : name;
        this.description = description == null ? "" : description;
        this.due = due;
        this.labelIds =
                labelIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(labelIds));
        this.memberIds =
                memberIds == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(memberIds));
        this.position = position == null ? "" : position;
    }
}
