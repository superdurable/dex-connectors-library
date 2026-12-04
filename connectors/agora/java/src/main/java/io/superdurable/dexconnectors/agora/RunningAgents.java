// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.agora;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

/** One page of current Conversational AI agents in provider order. */
public final class RunningAgents {
    /** Number of agents on this page. */
    public final long count;

    /** Running agents reported by the project. */
    public final List<RunningAgent> agents;

    /** Total matching agents across pages. */
    public final long total;

    /** Next-page cursor, empty when absent. */
    public final String cursor;

    /** Restore a page returned by the operation. */
    @JsonCreator
    public RunningAgents(
            @JsonProperty("count") long count,
            @JsonProperty("agents") List<RunningAgent> agents,
            @JsonProperty("total") long total,
            @JsonProperty("cursor") String cursor) {
        this.count = count;
        this.agents = agents;
        this.total = total;
        this.cursor = cursor;
    }

    /** A running Conversational AI agent and its creation timestamp. */
    public static final class RunningAgent {
        /** Provider-assigned agent ID. */
        public final String agentId;

        /** Running status reported by Agora. */
        public final String status;

        /** Creation time in Unix seconds. */
        public final long startTimestamp;

        /** Restore an agent from its Dex representation. */
        @JsonCreator
        public RunningAgent(
                @JsonProperty("agentId") String agentId,
                @JsonProperty("status") String status,
                @JsonProperty("startTimestamp") long startTimestamp) {
            this.agentId = agentId;
            this.status = status;
            this.startTimestamp = startTimestamp;
        }
    }
}
