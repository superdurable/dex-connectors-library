// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tianapi;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class HolidayStatusQuery implements Query<GetHolidayStatusInput, GetHolidayStatusOutput> {
    private final TianAPIClient client;
    private final QueryDefinition definition;

    HolidayStatusQuery(TianAPIClient client) {
        this.client = client;
        definition = TianAPIClient.definition("getHolidayStatus", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetHolidayStatusOutput> invoke(Call call, GetHolidayStatusInput input)
            throws InterruptedException {
        if (input == null || !validDate(input.date))
            return failed("defect", FailureKind.VALIDATION, "Invalid TianAPI calendar date");
        String token;
        try {
            token = client.key(call);
        } catch (TianAPIClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "TianAPI API key unavailable");
        }
        try (ProviderHttpResponse response = client.lookup(input.date, token)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "TianAPI rejected the lookup");
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            try {
                JsonNode wire =
                        TianAPIClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, input.date);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetHolidayStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetHolidayStatusOutput("", 0, 0),
                Receipt.empty(),
                new Failure(kind, "tianapi", "getHolidayStatus", message));
    }

    private QueryAttempt<GetHolidayStatusOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "tianapi", "getHolidayStatus", "TianAPI request failed"), delay);
    }

    private static boolean validDate(String date) {
        if (date == null || !date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return false;
        try {
            java.time.LocalDate.parse(date);
            return true;
        } catch (java.time.DateTimeException invalid) {
            return false;
        }
    }

    private QueryAttempt<GetHolidayStatusOutput> classify(JsonNode document, String date) {
        Long code = integer(document, "code");
        if (code == null) throw new IllegalArgumentException();
        JsonNode result = field(document, "result");
        GetHolidayStatusOutput match = null;
        if (result.isObject()) {
            JsonNode items = field(result, "list");
            if (items.isArray()) {
                for (JsonNode item : items) {
                    if (item.isNull()) continue;
                    String returnedDate = text(item, "date");
                    Long day = integer(item, "daycode"), rest = integer(item, "isnotwork");
                    if (items.size() == 1
                            && date.equals(returnedDate)
                            && day != null
                            && day >= 0
                            && day <= 3
                            && rest != null
                            && rest >= 0
                            && rest <= 1) {
                        match = new GetHolidayStatusOutput(date, day.intValue(), rest.intValue());
                    }
                }
            } else if (!items.isMissingNode() && !items.isNull())
                throw new IllegalArgumentException();
        } else if (!result.isMissingNode() && !result.isNull())
            throw new IllegalArgumentException();
        if (code == 130) return retry(FailureKind.RATE_LIMIT, Duration.ZERO);
        if (code == 100 || code == 120) return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        if (code != 200)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "TianAPI rejected the holiday request");
        if (match == null) throw new IllegalArgumentException();
        return QueryAttempt.branch("found", match, Receipt.empty(), null);
    }

    private static Long integer(JsonNode object, String name) {
        JsonNode value = field(object, name);
        if (value.isMissingNode() || value.isNull()) return null;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException();
        return value.longValue();
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        return result;
    }

    private static String text(JsonNode wire, String key) {
        JsonNode value = field(wire, key);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException();
        return value.textValue();
    }
}
