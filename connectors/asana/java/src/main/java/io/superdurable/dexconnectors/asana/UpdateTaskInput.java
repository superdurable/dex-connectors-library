// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Absolute changes to one task. Supply at least one field or a target section. */
public final class UpdateTaskInput {
    /** Decimal task GID. */
    @JsonProperty("taskId")
    public final String taskId;

    /** Complete or reopen the task. Omission preserves its state. */
    @JsonProperty("isCompleted")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isCompleted;

    /** Assign a GID, email or me. A blank value removes the assignment. */
    @JsonProperty("assigneeId")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String assigneeId;

    /** Due date in YYYY-MM-DD form. A blank value clears the date. */
    @JsonProperty("dueOn")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String dueOn;

    /** Set up to twenty custom field values. */
    @JsonProperty("customFields")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<CustomFieldValueInput> customFields;

    /** Move the task to the top of this section before changing fields. */
    @JsonProperty("sectionId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sectionId;

    /** Construct UpdateTaskInput from its wire fields. */
    @JsonCreator
    public UpdateTaskInput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("isCompleted") Boolean isCompleted,
            @JsonProperty("assigneeId") String assigneeId,
            @JsonProperty("dueOn") String dueOn,
            @JsonProperty("customFields") List<CustomFieldValueInput> customFields,
            @JsonProperty("sectionId") String sectionId) {
        this.taskId = taskId == null ? "" : taskId;
        this.isCompleted = isCompleted;
        this.assigneeId = assigneeId;
        this.dueOn = dueOn;
        this.customFields =
                customFields == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(customFields));
        this.sectionId = sectionId == null ? "" : sectionId;
    }
}
