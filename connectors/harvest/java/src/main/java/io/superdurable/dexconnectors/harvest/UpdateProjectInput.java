// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest project. */
public final class UpdateProjectInput {
    /** ID is the positive Harvest project ID. */
    public final long id;

    /** Name replaces the project name when supplied. */
    public final String name;

    /** IsActive sets whether the project is active or archived. */
    public final Boolean isActive;

    /** Code replaces the project code when supplied. */
    public final String code;

    /** Notes replace project notes when supplied. */
    public final String notes;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateProjectInput(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("isActive") Boolean isActive,
            @JsonProperty("code") String code,
            @JsonProperty("notes") String notes) {
        this.id = id;
        this.name = name;
        this.isActive = isActive;
        this.code = code;
        this.notes = notes;
    }
}
