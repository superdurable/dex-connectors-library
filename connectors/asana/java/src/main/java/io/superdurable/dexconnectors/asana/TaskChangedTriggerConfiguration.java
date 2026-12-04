// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.databind.JsonNode;

import java.util.Iterator;

/** Project picker output for one named taskChanged binding. */
public final class TaskChangedTriggerConfiguration {
    /** Optional workspace gid retained by the picker. */
    public final String workspaceId;

    /** Required decimal gid of the project to watch. */
    public final String projectId;

    /** Optional display name retained by the picker. */
    public final String projectName;

    /** Select a project and validate its gid and optional workspace gid. */
    public TaskChangedTriggerConfiguration(
            String workspaceId, String projectId, String projectName) {
        this.workspaceId = workspaceId == null ? "" : workspaceId;
        this.projectId = projectId == null ? "" : projectId;
        this.projectName = projectName == null ? "" : projectName;
        if (!AsanaQueries.gid(this.projectId)
                || (!this.workspaceId.isEmpty() && !AsanaQueries.gid(this.workspaceId)))
            throw new IllegalArgumentException(
                    "taskChanged requires a project gid and an optional workspace gid of 1 to 64"
                        + " digits");
    }

    static TaskChangedTriggerConfiguration fromPicker(JsonNode value) {
        Iterator<String> names = value.fieldNames();
        while (names.hasNext()) {
            switch (names.next()) {
                case "projectId":
                case "projectName":
                case "workspaceId":
                    break;
                default:
                    throw new IllegalArgumentException("Unknown Asana project picker field");
            }
        }
        return new TaskChangedTriggerConfiguration(
                AsanaQueries.text(value, "workspaceId"),
                AsanaQueries.text(value, "projectId"),
                AsanaQueries.text(value, "projectName"));
    }
}
