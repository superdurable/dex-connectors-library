// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import java.util.function.Function;
import java.util.regex.*;

abstract class HeapMutation<I, O> implements Mutation<I, O> {
    private static final Pattern TIMESTAMP =
            Pattern.compile(
                    "([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))");
    private final HeapClient client;
    private final String name, path, accepted;
    private final MutationDefinition definition;
    private final Function<Boolean, O> result;

    HeapMutation(
            HeapClient client,
            String name,
            String path,
            String accepted,
            Function<Boolean, O> result) {
        this.client = client;
        this.name = name;
        this.path = path;
        this.accepted = accepted;
        this.result = result;
        definition = HeapClient.definition(name, MutationDefinition.class);
        definition.validate();
    }

    public MutationDefinition definition() {
        return definition;
    }

    public String idempotencyKey(CallId id, I input) {
        return GoCompatibleJson.sha256Hex(id.value().getBytes(StandardCharsets.UTF_8));
    }

    abstract boolean addFields(ObjectNode document, Call call, I input);

    public MutationAttempt<O> invoke(Call call, I input) throws InterruptedException {
        ObjectNode document = HeapClient.JSON.createObjectNode().put("app_id", client.appId());
        if (input == null || !addFields(document, call, input)) return invalid();
        byte[] bytes =
                document.toString()
                        .replace("&", "\\u0026")
                        .replace("<", "\\u003c")
                        .replace(">", "\\u003e")
                        .replace("\u2028", "\\u2028")
                        .replace("\u2029", "\\u2029")
                        .getBytes(StandardCharsets.UTF_8);
        if (bytes.length > 65536) return invalid();
        try (ProviderHttpResponse response = client.post(path, bytes)) {
            int status = response.getStatusCode();
            Duration delay = HeapClient.retryDelay(response);
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200) {
                if (isRefusalStatus(status)
                        && ("setUserProperties".equals(name) || confirmedRefusal(response)))
                    return MutationAttempt.branch(
                            "providerRejected",
                            result.apply(false),
                            Receipt.empty(),
                            new Failure(
                                    FailureKind.PROVIDER_REJECTION,
                                    "heap",
                                    name,
                                    "Heap rejected HTTP " + status));
                return retry(FailureKind.AVAILABILITY, delay);
            }
            response.readBoundedBody(client.byteLimit());
            return MutationAttempt.branch(accepted, result.apply(true), Receipt.empty());
        } catch (BodyTooLargeException error) {
            return retry(FailureKind.RESPONSE_TOO_LARGE, Duration.ZERO);
        } catch (IOException error) {
            return retry(FailureKind.TRANSPORT, Duration.ZERO);
        }
    }

    private MutationAttempt<O> invalid() {
        return MutationAttempt.branch(
                "defect",
                result.apply(false),
                Receipt.empty(),
                new Failure(FailureKind.VALIDATION, "heap", name, "Invalid Heap input"));
    }

    private MutationAttempt<O> retry(FailureKind kind, Duration delay) {
        return MutationAttempt.retry(
                new Failure(kind, "heap", name, "Heap write could not be confirmed"), delay);
    }

    private static boolean isRefusalStatus(int status) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                return true;
            default:
                return false;
        }
    }

    private boolean confirmedRefusal(ProviderHttpResponse response) {
        try {
            String body =
                    new String(
                            response.readBoundedBody(client.byteLimit()), StandardCharsets.UTF_8);
            JsonNode node = HeapClient.JSON.readTree(body);
            if (node == null || !node.isObject() || node.size() != 1) return false;
            Map.Entry<String, JsonNode> entry = node.fields().next();
            return "error".equalsIgnoreCase(entry.getKey())
                    && entry.getValue().isTextual()
                    && !entry.getValue().textValue().isEmpty();
        } catch (IOException | BodyTooLargeException error) {
            return false;
        }
    }

    static boolean nameFits(String text, int limit) {
        return text != null
                && text.codePoints()
                        .anyMatch(point ->
                                !(Character.isSpaceChar(point)
                                        || (point >= 9 && point <= 13)
                                        || point == 0x85))
                && fits(text, limit);
    }

    private static boolean fits(String text, int limit) {
        return text != null
                && StandardCharsets.UTF_8.newEncoder().canEncode(text)
                && text.getBytes(StandardCharsets.UTF_8).length <= limit;
    }

    static boolean propertiesFit(Map<String, String> properties, boolean event, boolean user) {
        if (properties == null || properties.isEmpty()) return event;
        if (properties.size() > 50) return false;
        for (Map.Entry<String, String> entry : properties.entrySet()) {
            String key = entry.getKey();
            if (!nameFits(key, 1023) || !fits(entry.getValue(), 1023)) return false;
            if (user && ("id".equals(key.toLowerCase(Locale.ROOT)))) return false;
            if (event
                    && ("user_id".equals(key)
                            || "session_id".equals(key)
                            || "screen_name".equals(key))) return false;
        }
        return true;
    }

    static boolean validTimestamp(String text) {
        if (text.isEmpty()) return true;
        Matcher parts = TIMESTAMP.matcher(text);
        if (!parts.matches()) return false;
        try {
            LocalDate.of(number(parts, 1), number(parts, 2), number(parts, 3));
            return number(parts, 4) < 24
                    && number(parts, 5) < 60
                    && number(parts, 6) < 60
                    && number(parts, 7) <= 24
                    && number(parts, 8) <= 60;
        } catch (DateTimeException error) {
            return false;
        }
    }

    private static int number(Matcher matcher, int group) {
        String value = matcher.group(group);
        return value == null ? 0 : Integer.parseInt(value);
    }

    static final class SetUserProperties
            extends HeapMutation<SetUserPropertiesInput, UserPropertiesResult> {
        SetUserProperties(HeapClient client) {
            super(
                    client,
                    "setUserProperties",
                    "/api/add_user_properties",
                    "accepted",
                    UserPropertiesResult::new);
        }

        boolean addFields(ObjectNode document, Call call, SetUserPropertiesInput input) {
            if (!nameFits(input.identity, 255) || !propertiesFit(input.properties, false, true))
                return false;
            document.put("identity", input.identity);
            if (input.properties != null && !input.properties.isEmpty())
                document.set(
                        "properties", HeapClient.JSON.valueToTree(new TreeMap<>(input.properties)));
            return true;
        }
    }

    static final class SetAccountProperties
            extends HeapMutation<SetAccountPropertiesInput, AccountPropertiesResult> {
        SetAccountProperties(HeapClient client) {
            super(
                    client,
                    "setAccountProperties",
                    "/api/add_account_properties",
                    "accepted",
                    AccountPropertiesResult::new);
        }

        boolean addFields(ObjectNode document, Call call, SetAccountPropertiesInput input) {
            if (!nameFits(input.accountId, 255) || !propertiesFit(input.properties, false, false))
                return false;
            document.put("account_id", input.accountId);
            if (input.properties != null && !input.properties.isEmpty())
                document.set(
                        "properties", HeapClient.JSON.valueToTree(new TreeMap<>(input.properties)));
            return true;
        }
    }

    static final class TrackEvent extends HeapMutation<TrackEventInput, EventTracked> {
        TrackEvent(HeapClient client) {
            super(client, "trackEvent", "/api/track", "tracked", EventTracked::new);
        }

        boolean addFields(ObjectNode document, Call call, TrackEventInput input) {
            if (!nameFits(input.identity, 255) || !propertiesFit(input.properties, true, false))
                return false;
            document.put("identity", input.identity);
            if (!nameFits(input.event, 1024) || !validTimestamp(input.timestamp)) return false;
            document.put("event", input.event);
            if (!input.timestamp.isEmpty()) document.put("timestamp", input.timestamp);
            document.put(
                    "idempotency_key",
                    call.getIdempotencyKey() == null ? "" : call.getIdempotencyKey());
            if (input.properties != null && !input.properties.isEmpty())
                document.set(
                        "properties", HeapClient.JSON.valueToTree(new TreeMap<>(input.properties)));
            return true;
        }
    }
}
