// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Duration;
import java.util.*;

final class TrackEventOperation implements Mutation<TrackEventInput, EventImportResult> {
    private static final String OP = "trackEvent";
    private static final EventImportResult EMPTY = new EventImportResult(false);
    private static final Set<Integer> REFUSALS =
            new HashSet<>(Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422));
    private final MixpanelClient client;

    TrackEventOperation(MixpanelClient client) {
        this.client = client;
    }

    @Override
    public MutationDefinition definition() {
        return MixpanelClient.definition(OP, MutationDefinition.class);
    }

    @Override
    public String idempotencyKey(CallId callId, TrackEventInput input) {
        byte[] hash;
        try {
            hash =
                    MessageDigest.getInstance("SHA-256")
                            .digest(callId.value().getBytes(StandardCharsets.UTF_8));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
        StringBuilder key = new StringBuilder(36);
        for (int i = 0; i < 16; i++) {
            if (i == 4 || i == 6 || i == 8 || i == 10) key.append('-');
            key.append(Character.forDigit((hash[i] & 255) >>> 4, 16))
                    .append(Character.forDigit(hash[i] & 15, 16));
        }
        return key.toString();
    }

    @Override
    public MutationAttempt<EventImportResult> invoke(Call call, TrackEventInput input)
            throws InterruptedException {
        String key = call.getIdempotencyKey();
        if (input == null
                || MixpanelWire.blank(input.event)
                || MixpanelWire.blank(input.distinctID)
                || input.time <= 0
                || key == null
                || key.getBytes(StandardCharsets.UTF_8).length != 36)
            return defect("event, distinctID, time, and stable call identity are required");
        ObjectNode payload = MixpanelClient.JSON.createObjectNode().put("event", input.event);
        ObjectNode props =
                payload.putObject("properties")
                        .put("time", input.time)
                        .put("distinct_id", input.distinctID)
                        .put("$insert_id", key)
                        .put("ip", 0);
        for (Map.Entry<String, String> field : input.properties.entrySet()) {
            if (MixpanelWire.blank(field.getKey()) || props.has(field.getKey()))
                return defect("event properties include a reserved or blank name");
            props.put(field.getKey(), field.getValue() == null ? "" : field.getValue());
        }
        String json = MixpanelClient.JSON.createArrayNode().add(payload).toString();
        byte[] body =
                json.replace("<", "\\u003c")
                        .replace(">", "\\u003e")
                        .replace("&", "\\u0026")
                        .replace("\u2028", "\\u2028")
                        .replace("\u2029", "\\u2029")
                        .getBytes(StandardCharsets.UTF_8);
        if (body.length >= 1 << 20) return defect("event payload is invalid or too large");
        try {
            JsonNode answer =
                    MixpanelWire.read(
                            MixpanelWire.utf8(
                                    client.send(
                                            call,
                                            OP,
                                            "POST",
                                            client.config.baseUrl
                                                    + "/import?project_id="
                                                    + client.config.projectId
                                                    + "&strict=1",
                                            body,
                                            "application/json")));
            if (MixpanelWire.integer(answer, "code") != 200
                    || MixpanelWire.integer(answer, "num_records_imported") != 1
                    || !"OK".equals(MixpanelWire.text(answer, "status"))) throw new IOException();
            return MutationAttempt.branch("imported", new EventImportResult(true), Receipt.empty());
        } catch (DispatchFailure error) {
            if (REFUSALS.contains(error.refusal))
                return MutationAttempt.branch(
                        "providerRejected", EMPTY, Receipt.empty(), error.failure(OP));
            if (error.refusal != 0)
                return MutationAttempt.retry(
                        new Failure(
                                FailureKind.AVAILABILITY,
                                "mixpanel",
                                OP,
                                "Mixpanel answered event import with HTTP "
                                        + error.refusal
                                        + ", so its outcome is unknown"),
                        Duration.ZERO);
            if (error.kind == FailureKind.AUTHENTICATION)
                return MutationAttempt.branch("defect", EMPTY, Receipt.empty(), error.failure(OP));
            return MutationAttempt.retry(error.failure(OP), error.delay);
        } catch (IOException malformed) {
            return MutationAttempt.retry(
                    new Failure(
                            FailureKind.PROTOCOL,
                            "mixpanel",
                            OP,
                            "Mixpanel returned an unusable import confirmation"),
                    Duration.ZERO);
        }
    }

    private static MutationAttempt<EventImportResult> defect(String message) {
        return MutationAttempt.branch(
                "defect",
                EMPTY,
                Receipt.empty(),
                new Failure(FailureKind.VALIDATION, "mixpanel", OP, message));
    }
}
