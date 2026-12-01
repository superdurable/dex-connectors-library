// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.sdk.Call;

final class JiraTransitionHistory {
    final boolean canSelect;
    final Plan plan;

    private JiraTransitionHistory(boolean canSelect, Plan plan) {
        this.canSelect = canSelect;
        this.plan = plan;
    }

    static JiraTransitionHistory read(Call call) {
        Context context = call.getContext();
        int attempt = context.getAttempt();
        JiraTransitionHistory initial = new JiraTransitionHistory(attempt == 1, null);
        if (!context.hasLastHeartbeatValue()) return initial;
        JsonNode heartbeat = context.getLastHeartbeatValue(JsonNode.class);
        if (heartbeat == null || !heartbeat.isObject()) return initial;

        try {
            Marker root = new Marker(heartbeat);
            Plan plan = new Plan(heartbeat);
            if (root.state.isEmpty() && call.getId().value().equals(root.callId) && plan.isComplete()) {
                return new JiraTransitionHistory(false, plan);
            }
            Marker previous = root.state.isEmpty()
                    ? new Marker(JiraIssueWire.object(heartbeat.path("singleDispatchMarkers")).path(call.getId().value()))
                    : root;
            if (call.getId().value().equals(previous.callId) && previous.attempt == attempt - 1
                    && previous.providerId.isEmpty()
                    && ("notSent".equals(previous.state) || "canResend".equals(previous.state))) {
                return new JiraTransitionHistory(true, null);
            }
        } catch (IllegalArgumentException invalid) {
            // An unrecognized heartbeat on a retry cannot authorize a new transition.
        }
        return initial;
    }

    void recordNotSent(Call call) {
        if (!canSelect || plan != null) return;
        try {
            call.getContext().recordHeartbeat(checkpoint(call).put("state", "notSent"));
        } catch (RuntimeException unavailable) {
            // A lost notSent record only makes a retry read without sending.
        }
    }

    void recordPlan(Call call, Issue.Status source, TransitionReference chosen) {
        call.getContext().recordHeartbeat(checkpoint(call)
                .put("transitionId", chosen.id)
                .put("transitionName", chosen.name)
                .put("sourceStatusId", source.id)
                .put("destinationStatusId", chosen.destinationStatus.id));
    }

    private static ObjectNode checkpoint(Call call) {
        return JiraClient.JSON.createObjectNode()
                .put("callId", call.getId().value()).put("attempt", call.getContext().getAttempt());
    }

    static final class Plan {
        final String transitionId;
        final String transitionName;
        final String sourceStatusId;
        final String destinationStatusId;

        Plan(JsonNode checkpoint) {
            transitionId = JiraIssueWire.text(checkpoint.path("transitionId"));
            transitionName = JiraIssueWire.text(checkpoint.path("transitionName"));
            sourceStatusId = JiraIssueWire.text(checkpoint.path("sourceStatusId"));
            destinationStatusId = JiraIssueWire.text(checkpoint.path("destinationStatusId"));
        }

        boolean isComplete() {
            return !transitionId.isEmpty() && !sourceStatusId.isEmpty() && !destinationStatusId.isEmpty();
        }
    }

    private static final class Marker {
        final String callId;
        final int attempt;
        final String state;
        final String providerId;

        Marker(JsonNode marker) {
            JiraIssueWire.object(marker);
            callId = JiraIssueWire.text(marker.path("callId"));
            state = JiraIssueWire.text(marker.path("state"));
            providerId = JiraIssueWire.text(marker.path("providerId"));
            JsonNode number = marker.path("attempt");
            if (!JiraIssueWire.absent(number) && (!number.isIntegralNumber() || !number.canConvertToInt())) {
                throw new IllegalArgumentException("Invalid Jira checkpoint attempt");
            }
            attempt = number.intValue();
        }
    }
}
