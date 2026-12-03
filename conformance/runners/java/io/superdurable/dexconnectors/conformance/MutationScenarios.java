// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.conformance;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dex.Context;
import io.superdurable.dexconnectors.sdk.*;

import java.time.Instant;
import java.util.List;
import java.util.function.IntSupplier;

/** Replay Go-recorded mutation attempts through the SDK with a durable checkpoint. */
public final class MutationScenarios {
    private MutationScenarios() {}

    private static final ObjectMapper JSON =
            new ObjectMapper().enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);

    private static int compareValues(JsonNode left, JsonNode right) {
        if (left.isNumber() && right.isNumber())
            return left.decimalValue().compareTo(right.decimalValue());
        return left.equals(right) ? 0 : 1;
    }

    public static <I, O> void replay(
            Mutation<I, O> operation,
            Call original,
            I input,
            JsonNode scenario,
            IntSupplier attempted,
            IntSupplier sent)
            throws Exception {
        replay(operation, original, input, scenario, attempted, sent, Instant.now());
    }

    /** Replay a fixture whose provider timestamps and checkpoints depend on a fixed start time. */
    public static <I, O> void replay(
            Mutation<I, O> operation,
            Call original,
            I input,
            JsonNode scenario,
            IntSupplier attempted,
            IntSupplier sent,
            Instant firstAttemptAt)
            throws Exception {
        assertEquals(
                scenario.required("idempotencyKey").asText(),
                operation.idempotencyKey(original.getId(), input));
        JsonNode restored = scenario.get("priorHeartbeat");
        int first = restored == null ? 1 : restored.path("attempt").asInt() + 1;
        JsonNode prior =
                restored != null && restored.has("value") ? restored.get("value") : restored;
        List<JsonNode> expectedAttempts = new java.util.ArrayList<>();
        scenario.path("intermediate").forEach(expectedAttempts::add);
        expectedAttempts.add(scenario.required("expected"));
        assertEquals(scenario.path("attempts").asInt(1), expectedAttempts.size());
        String scenarioName = scenario.required("name").asText();
        for (int index = 0; index < expectedAttempts.size(); index++) {
            JsonNode expected = expectedAttempts.get(index);
            boolean isIntermediate = index + 1 < expectedAttempts.size();
            RecordedStepAttempt attempt =
                    new RecordedStepAttempt(scenarioName, first + index, prior, firstAttemptAt);
            Call call =
                    Call.create(
                            original.getId(),
                            original.getConnection(),
                            original.getOperation(),
                            attempt.context(),
                            operation.definition().getMaxSends());
            try {
                MutationResult<O> result = ConnectorOperations.runMutation(operation, call, input);
                assertFalse(isIntermediate);
                assertFalse(expected.required("retry").asBoolean());
                assertEquals(expected.required("branch").asText(), result.getBranch());
                JsonNode output = JSON.readTree(JSON.writeValueAsBytes(result.getValue()));
                assertTrue(
                        expected.required("output")
                                .equals(MutationScenarios::compareValues, output),
                        () ->
                                "Expected "
                                        + expected.required("output")
                                        + " but received "
                                        + output);
                assertEquals(
                        expected.required("uncertain").asBoolean(),
                        "uncertain".equals(result.getBranch()));
                assertEquals(
                        expected.required("failureKind").asText(),
                        result.getFailure() == null ? "" : result.getFailure().getKind().name());
                assertEquals(0, expected.required("retryAfterMs").asLong());
            } catch (RetryException retry) {
                assertTrue(isIntermediate || expected.required("retry").asBoolean());
                if (!isIntermediate) {
                    assertFalse(expected.required("uncertain").asBoolean());
                    assertEquals("", expected.required("branch").asText());
                }
                assertEquals(
                        expected.required("failureKind").asText(),
                        retry.getFailure().getKind().name());
                assertEquals(
                        expected.required("retryAfterMs").asLong(),
                        retry.getRetryAfter().toMillis());
            }
            if (expected.has("exchangeCount"))
                assertEquals(expected.get("exchangeCount").asInt(), attempted.getAsInt());
            if (isMutationTarget("CONNECTOR_CONFORMANCE_MUTATE_EXTRA_HEARTBEAT", scenarioName)
                    && !expected.has("heartbeat")) {
                attempt.context()
                        .recordHeartbeat(JSON.createObjectNode().put("__extra_heartbeat__", true));
            }
            assertEquals(
                    expected.has("heartbeat"),
                    attempt.hasWrittenHeartbeat,
                    scenarioName + ": heartbeat write differs from Go recording");
            if (attempt.hasWrittenHeartbeat) {
                JsonNode recorded = expected.required("heartbeat");
                String callId = original.getId().value();
                if (isClearedHeartbeat(recorded)) {
                    assertTrue(attempt.isCleared, scenarioName + ": the heartbeat must be cleared");
                } else if (attempt.isCleared) {
                    fail(scenarioName + ": the heartbeat was cleared but Go recorded " + recorded);
                } else if (recorded.has("singleDispatchMarkers")) {
                    assertEquals(recorded, attempt.written);
                } else if (!recorded.has("callId") || !attempt.written.has("singleDispatchMarkers")) {
                    assertTrue(recorded.equals(MutationScenarios::compareValues, attempt.written));
                } else {
                    JsonNode entries = attempt.written.required("singleDispatchMarkers");
                    assertEquals(1, entries.size());
                    com.fasterxml.jackson.databind.node.ObjectNode marker =
                            entries.required(callId).deepCopy();
                    if (!recorded.has("sendCount")) {
                        JsonNode previousMarker =
                                prior != null && prior.has("singleDispatchMarkers")
                                        ? prior.path("singleDispatchMarkers").path(callId)
                                        : prior;
                        int priorSends = attempt.attempt - 1;
                        if (previousMarker != null
                                && callId.equals(previousMarker.path("callId").asText())) {
                            int lastAttempt = previousMarker.required("attempt").asInt();
                            int legacyCount =
                                    lastAttempt
                                            - ("claimed"
                                                            .equals(
                                                                    previousMarker
                                                                            .path("state")
                                                                            .asText())
                                                    ? 0
                                                    : 1);
                            priorSends =
                                    previousMarker.path("sendCount").asInt(legacyCount)
                                            + attempt.attempt
                                            - 1
                                            - lastAttempt;
                        }
                        int count =
                                priorSends
                                        + ("claimed".equals(recorded.required("state").asText())
                                                ? 1
                                                : 0);
                        assertEquals(
                                count, marker.remove("sendCount").intValue(), "possible sends");
                    }
                    assertEquals(recorded, marker);
                }
                // The next attempt resumes from the format persisted by the recorded Go worker.
                prior = isClearedHeartbeat(recorded) ? null : recorded;
            }
        }
        assertEquals(
                scenario.required("expected").required("requestCount").asInt(), sent.getAsInt());
        assertEquals(scenario.required("exchanges").size(), attempted.getAsInt());
    }

    /** Report the Go recording of a heartbeat sent without details. */
    private static boolean isClearedHeartbeat(JsonNode recorded) {
        return recorded.isObject()
                && recorded.size() == 1
                && recorded.path("cleared").asBoolean(false);
    }

    /** Report whether the mutation self-test names this scenario in a mutation variable. */
    private static boolean isMutationTarget(String variable, String scenarioName) {
        return scenarioName.equals(System.getenv(variable));
    }

    private static final class RecordedStepAttempt {
        final String scenarioName;
        final int attempt;
        final JsonNode prior;
        JsonNode written;
        boolean hasWrittenHeartbeat;
        boolean isCleared;

        final java.time.Instant firstAttemptAt;

        RecordedStepAttempt(
                String scenarioName,
                int attempt,
                JsonNode prior,
                java.time.Instant firstAttemptAt) {
            this.scenarioName = scenarioName;
            this.firstAttemptAt = firstAttemptAt;
            this.attempt = attempt;
            this.prior = prior;
        }

        /** Record a heartbeat as Dex persists it; a null value clears the details. */
        void recordHeartbeat(Object value) {
            hasWrittenHeartbeat = true;
            isCleared = value == null;
            written = isCleared ? null : JSON.valueToTree(value);
            if (isMutationTarget("CONNECTOR_CONFORMANCE_MUTATE_HEARTBEAT", scenarioName)) {
                written = JSON.createObjectNode().put("__wrong_heartbeat_shape__", true);
                isCleared = false;
            }
            if (isCleared
                    && isMutationTarget("CONNECTOR_CONFORMANCE_MUTATE_CLEAR_AS_NULL", scenarioName)) {
                written = com.fasterxml.jackson.databind.node.NullNode.getInstance();
                isCleared = false;
            }
        }

        Context context() {
            return (Context)
                    java.lang.reflect.Proxy.newProxyInstance(
                            Context.class.getClassLoader(),
                            new Class<?>[] {Context.class},
                            (proxy, method, arguments) -> {
                                switch (method.getName()) {
                                    case "getAttempt":
                                        return attempt;
                                    case "getFirstAttemptAt":
                                        return firstAttemptAt;
                                    case "getAttemptDeadline":
                                        return java.time.Instant.now().plusSeconds(30);
                                    case "getTimeStamp":
                                        return java.time.Instant.now();
                                    case "hasLastHeartbeatValue":
                                        return prior != null;
                                    case "getLastHeartbeatValue":
                                        return JSON.convertValue(prior, (Class<?>) arguments[0]);
                                    case "recordHeartbeat":
                                        recordHeartbeat(arguments[0]);
                                        return null;
                                    case "isCancellationRequested":
                                        return false;
                                    case "hashCode":
                                        return System.identityHashCode(proxy);
                                    case "equals":
                                        return proxy == arguments[0];
                                    case "toString":
                                        return "RecordedStepAttempt";
                                    default:
                                        throw new UnsupportedOperationException(method.getName());
                                }
                            });
        }
    }
}
