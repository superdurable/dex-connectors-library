// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend Automations queries. */
public final class AutomationsModels {
    private AutomationsModels() {}

    /** Resend fields for GetAutomationInput. */
    public static final class GetAutomationInput {
        /** ID is the automation ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetAutomationInput from its wire fields. */
        @JsonCreator
        public GetAutomationInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for Automation. */
    public static final class Automation {
        /** ID is the automation ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the automation name. */
        @JsonProperty("name")
        public final String name;

        /** Status is enabled or disabled. */
        @JsonProperty("status")
        public final String status;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** UpdatedAt is the update timestamp. */
        @JsonProperty("updated_at")
        public final String updatedAt;

        /** Construct Automation from its wire fields. */
        @JsonCreator
        public Automation(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("status") String status,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("updated_at") String updatedAt) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.status = status == null ? "" : status;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.updatedAt = updatedAt == null ? "" : updatedAt;
        }
    }

    /** Resend fields for ListAutomationsInput. */
    public static final class ListAutomationsInput {
        /** Status is enabled or disabled; blank includes both. */
        @JsonProperty("status")
        public final String status;

        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive automation cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListAutomationsInput from its wire fields. */
        @JsonCreator
        public ListAutomationsInput(
                @JsonProperty("status") String status,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.status = status == null ? "" : status;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for AutomationPage. */
    public static final class AutomationPage {
        /** Data contains safe automation metadata. */
        @JsonProperty("data")
        public final List<Automation> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct AutomationPage from its wire fields. */
        @JsonCreator
        public AutomationPage(
                @JsonProperty("data") List<Automation> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetAutomationRunInput. */
    public static final class GetAutomationRunInput {
        /** AutomationID is the automation ID. */
        @JsonProperty("automationId")
        public final String automationId;

        /** RunID is the run ID. */
        @JsonProperty("runId")
        public final String runId;

        /** Construct GetAutomationRunInput from its wire fields. */
        @JsonCreator
        public GetAutomationRunInput(
                @JsonProperty("automationId") String automationId,
                @JsonProperty("runId") String runId) {
            this.automationId = automationId == null ? "" : automationId;
            this.runId = runId == null ? "" : runId;
        }
    }

    /** Resend fields for AutomationRun. */
    public static final class AutomationRun {
        /** ID is the run ID. */
        @JsonProperty("id")
        public final String id;

        /** Status is running, completed, failed, or cancelled. */
        @JsonProperty("status")
        public final String status;

        /** StartedAt is the optional start timestamp. */
        @JsonProperty("started_at")
        public final String startedAt;

        /** CompletedAt is the optional completion timestamp. */
        @JsonProperty("completed_at")
        public final String completedAt;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Construct AutomationRun from its wire fields. */
        @JsonCreator
        public AutomationRun(
                @JsonProperty("id") String id,
                @JsonProperty("status") String status,
                @JsonProperty("started_at") String startedAt,
                @JsonProperty("completed_at") String completedAt,
                @JsonProperty("created_at") String createdAt) {
            this.id = id == null ? "" : id;
            this.status = status == null ? "" : status;
            this.startedAt = startedAt == null ? "" : startedAt;
            this.completedAt = completedAt == null ? "" : completedAt;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }

    /** Resend fields for ListAutomationRunsInput. */
    public static final class ListAutomationRunsInput {
        /** AutomationID is the automation ID. */
        @JsonProperty("automationId")
        public final String automationId;

        /** Status filters by a comma-separated list of running, completed, failed, cancelled. */
        @JsonProperty("status")
        public final String status;

        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive run cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListAutomationRunsInput from its wire fields. */
        @JsonCreator
        public ListAutomationRunsInput(
                @JsonProperty("automationId") String automationId,
                @JsonProperty("status") String status,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.automationId = automationId == null ? "" : automationId;
            this.status = status == null ? "" : status;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for AutomationRunPage. */
    public static final class AutomationRunPage {
        /** Data contains safe run status metadata. */
        @JsonProperty("data")
        public final List<AutomationRun> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct AutomationRunPage from its wire fields. */
        @JsonCreator
        public AutomationRunPage(
                @JsonProperty("data") List<AutomationRun> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
