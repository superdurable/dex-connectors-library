// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

class HarvestUpdate<I, O> implements Mutation<I, O> {
    final HarvestClient client;
    private final String operation, collection;
    private final HarvestQuery.Decoder<O> decode;
    private final O empty;
    private final MutationDefinition definition;

    HarvestUpdate(
            HarvestClient client,
            String operation,
            String collection,
            HarvestQuery.Decoder<O> decode,
            O empty) {
        this.client = client;
        this.operation = operation;
        this.collection = collection;
        this.decode = decode;
        this.empty = empty;
        this.definition = HarvestClient.definition(operation, MutationDefinition.class);
        definition.validate();
    }

    @Override
    public MutationDefinition definition() {
        return definition;
    }

    @Override
    public String idempotencyKey(CallId id, I input) {
        return id.value();
    }

    @Override
    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        if (input == null)
            return failed("defect", FailureKind.VALIDATION, "Harvest update is absent");
        JsonNode fields = HarvestClient.JSON.valueToTree(input);
        String path = collection;
        if (!collection.equals("/company")) {
            long id = fields.path("id").asLong();
            if (id <= 0) return failed("defect", FailureKind.VALIDATION, "Invalid Harvest ID");
            path += "/" + id;
        }
        ObjectNode payload = HarvestClient.JSON.createObjectNode();
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            String key = entry.getKey();
            JsonNode value = entry.getValue();
            if (key.equals("id") || value.isNull()) continue;
            if (!validField(key, value))
                return failed("defect", FailureKind.VALIDATION, "Invalid Harvest update field");
            payload.set(
                    key.equals("weeklyCapacitySeconds")
                            ? "weekly_capacity"
                            : key.replaceAll("([A-Z])", "_$1").toLowerCase(Locale.ROOT),
                    value);
        }
        String term = payload.path("payment_term").asText("");
        if (payload.isEmpty()
                || (!payload.path("due_date").asText("").isEmpty()
                        && !term.isEmpty()
                        && !term.equals("custom")))
            return failed("defect", FailureKind.VALIDATION, "Invalid Harvest update fields");
        try {
            return dispatchPatch(
                    call, path, HarvestClient.JSON.writeValueAsBytes(payload), "updated");
        } catch (com.fasterxml.jackson.core.JsonProcessingException invalid) {
            return failed("defect", FailureKind.VALIDATION, "Invalid Harvest update fields");
        }
    }

    final MutationAttempt<O> dispatchPatch(Call call, String path, byte[] body, String success)
            throws InterruptedException {
        try {
            SecretString key = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send("PATCH", key, path, body)) {
                int status = response.getStatusCode();
                if (status == 200 || status == 204) {
                    byte[] confirmation = response.readBoundedBody(client.byteLimit());
                    try {
                        JsonNode root =
                                HarvestClient.JSON.readTree(
                                        new String(confirmation, StandardCharsets.UTF_8));
                        if (root == null || !root.isObject())
                            throw new IOException("Missing Harvest record");
                        return MutationAttempt.branch(
                                success, decode.read(root), Receipt.empty(), null);
                    } catch (IOException invalid) {
                        return retry(FailureKind.PROTOCOL, "Invalid Harvest record", Duration.ZERO);
                    }
                }
                if (status == 429 || status == 503)
                    return retry(
                            status == 429 ? FailureKind.RATE_LIMIT : FailureKind.AVAILABILITY,
                            "Harvest deferred the update",
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now()));
                if (status < 400)
                    return retry(
                            FailureKind.PROTOCOL,
                            "Unexpected Harvest update status",
                            Duration.ZERO);
                if (Arrays.asList(400, 401, 403, 404, 411, 413, 414, 415, 422).contains(status)
                        && HarvestRecords.isDefiniteRefusal(response, client.byteLimit())) {
                    if (status == 404)
                        return failed(
                                collection.equals("/company") ? "providerRejected" : "notFound",
                                FailureKind.NOT_FOUND,
                                "Harvest record was not found");
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Harvest rejected the update");
                }
                return retry(
                        FailureKind.AVAILABILITY,
                        "Harvest update outcome is unknown",
                        Duration.ZERO);
            }
        } catch (HarvestClient.CredentialFailure failure) {
            return failed("defect", FailureKind.AUTHENTICATION, "Invalid Harvest credentials");
        } catch (IOException | BodyTooLargeException unavailable) {
            return retry(FailureKind.TRANSPORT, "Harvest request failed", Duration.ZERO);
        }
    }

    final MutationAttempt<O> failed(String branch, FailureKind kind, String message) {
        return MutationAttempt.branch(
                branch, empty, Receipt.empty(), new Failure(kind, "harvest", operation, message));
    }

    final MutationAttempt<O> retry(FailureKind kind, String message, Duration delay) {
        return MutationAttempt.retry(new Failure(kind, "harvest", operation, message), delay);
    }

    private static boolean validField(String key, JsonNode value) {
        String text = value.asText();
        int size = text.getBytes(StandardCharsets.UTF_8).length;
        switch (key) {
            case "name":
            case "firstName":
            case "lastName":
                return size <= 255
                        && text.codePoints()
                                .anyMatch(c ->
                                        !(Character.isSpaceChar(c)
                                                || c >= 9 && c <= 13
                                                || c == 0x85));
            case "address":
            case "notes":
                return size <= 10000;
            case "code":
                return size <= 255;
            case "number":
                return size <= 100;
            case "subject":
                return size <= 500;
            case "email":
                return text.isEmpty() || size <= 320 && validEmail(text);
            case "currency":
                return text.isEmpty() || text.matches("[A-Z]{3}");
            case "spentDate":
            case "dueDate":
                return key.equals("dueDate") && text.isEmpty() || HarvestRecords.validDate(text);
            case "paymentTerm":
                return Arrays.asList(
                                "",
                                "custom",
                                "upon receipt",
                                "net 15",
                                "net 30",
                                "net 45",
                                "net 60")
                        .contains(text);
            case "weeklyCapacitySeconds":
                return value.asLong() > 0 && value.asLong() <= 604800;
            case "taskId":
            case "projectId":
                return value.asLong() > 0;
            case "hours":
            case "defaultHourlyRate":
            case "totalCost":
                return value.isNumber()
                        && Double.isFinite(value.doubleValue())
                        && value.doubleValue() >= 0
                        && (!key.equals("totalCost") || value.doubleValue() > 0);
            case "isActive":
            case "isContractor":
            case "wantsTimestampTimers":
            case "billableByDefault":
            case "isDefault":
            case "billable":
                return value.isBoolean();
            default:
                return false;
        }
    }

    private static boolean validEmail(String value) {
        String[] parts = value.split("@", -1);
        if (parts.length != 2 || !dotAtom(parts[0])) return false;
        String domain = parts[1];
        if (domain.startsWith("[") && domain.endsWith("]")) {
            String literal = domain.substring(1, domain.length() - 1);
            if (literal.contains(":")) {
                try {
                    return !literal.contains("%")
                            && new java.net.URI("http://[" + literal + "]").getHost() != null
                            && literal.matches("[a-fA-F0-9.:]+");
                } catch (java.net.URISyntaxException e) {
                    return false;
                }
            }
            String[] octets = literal.split("\\.", -1);
            return octets.length == 4
                    && Arrays.stream(octets)
                            .allMatch(s ->
                                    s.matches("0|[1-9][0-9]{0,2}") && Integer.parseInt(s) <= 255);
        }
        return dotAtom(domain);
    }

    private static boolean dotAtom(String value) {
        return Arrays.stream(value.split("\\.", -1))
                .allMatch(s ->
                        !s.isEmpty()
                                && s.codePoints()
                                        .allMatch(c ->
                                                c >= 128
                                                        || c >= 33
                                                                && c <= 126
                                                                && "()<>[]:;@\\\", ".indexOf(c)
                                                                        < 0));
    }
}
