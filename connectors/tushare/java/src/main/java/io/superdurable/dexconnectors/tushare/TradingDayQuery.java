// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TradingDayQuery implements Query<GetTradingDayInput, GetTradingDayOutput> {
    private final TushareClient client;
    private final QueryDefinition definition;

    TradingDayQuery(TushareClient client) {
        this.client = client;
        definition = TushareClient.definition("getTradingDay", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetTradingDayOutput> invoke(Call call, GetTradingDayInput input)
            throws InterruptedException {
        if (input == null
                || !("SSE".equals(input.exchange)
                        || "SZSE".equals(input.exchange)
                        || "BSE".equals(input.exchange))
                || !validDate(input.date))
            return failed("defect", FailureKind.VALIDATION, "Invalid Tushare calendar date");
        String token;
        try {
            token = client.token(call);
        } catch (TushareClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Tushare API key unavailable");
        }
        try (ProviderHttpResponse response = client.lookup(input, token)) {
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
                        "Tushare rejected the lookup");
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
                        TushareClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, input, delay);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetTradingDayOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetTradingDayOutput("", "", false, ""),
                Receipt.empty(),
                new Failure(kind, "tushare", "getTradingDay", message));
    }

    private QueryAttempt<GetTradingDayOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "tushare", "getTradingDay", "Tushare request failed"), delay);
    }

    private static boolean validDate(String date) {
        if (date == null || !date.matches("[0-9]{8}")) return false;
        try {
            java.time.LocalDate.parse(date, java.time.format.DateTimeFormatter.BASIC_ISO_DATE);
            return true;
        } catch (java.time.DateTimeException invalid) {
            return false;
        }
    }

    private QueryAttempt<GetTradingDayOutput> classify(
            JsonNode document, GetTradingDayInput input, Duration delay) {
        JsonNode code = field(document, "code");
        if (!code.isIntegralNumber() || !code.canConvertToLong())
            throw new IllegalArgumentException();
        JsonNode data = field(document, "data");
        JsonNode fields = memberArray(data, "fields");
        JsonNode rows = memberArray(data, "items");
        for (JsonNode name : fields)
            if (!name.isNull() && !name.isTextual()) throw new IllegalArgumentException();
        for (JsonNode row : rows)
            if (!row.isNull() && !row.isArray()) throw new IllegalArgumentException();
        long status = code.longValue();
        if (status == 2002)
            return failed(
                    "providerRejected",
                    FailureKind.AUTHORIZATION,
                    "Tushare calendar permission denied");
        if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
        if (status >= 500 && status <= 599) return retry(FailureKind.AVAILABILITY, delay);
        if (status != 0)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Tushare rejected the calendar request");
        if (fields.size() != 4
                || !"exchange".equals(fields.get(0).textValue())
                || !"cal_date".equals(fields.get(1).textValue())
                || !"is_open".equals(fields.get(2).textValue())
                || !"pretrade_date".equals(fields.get(3).textValue()))
            throw new IllegalArgumentException();
        if (rows.size() == 0)
            return failed("noData", FailureKind.NOT_FOUND, "No matching calendar date");
        JsonNode row = rows.get(0);
        if (rows.size() != 1
                || row.size() != 4
                || !input.exchange.equals(row.get(0).textValue())
                || !input.date.equals(row.get(1).textValue())) throw new IllegalArgumentException();
        JsonNode open = row.get(2);
        if (!open.isNull()
                && (!open.isIntegralNumber()
                        || !open.canConvertToInt()
                        || (open.intValue() != 0 && open.intValue() != 1)))
            throw new IllegalArgumentException();
        JsonNode prior = row.get(3);
        String previous = prior.isNull() ? "" : prior.textValue();
        if (previous == null
                || (!previous.isEmpty() && previous.getBytes(StandardCharsets.UTF_8).length != 8))
            throw new IllegalArgumentException();
        return QueryAttempt.branch(
                "found",
                new GetTradingDayOutput(input.exchange, input.date, open.intValue() == 1, previous),
                Receipt.empty(),
                null);
    }

    private static JsonNode memberArray(JsonNode data, String name) {
        if (data.isMissingNode() || data.isNull())
            return com.fasterxml.jackson.databind.node.MissingNode.getInstance();
        JsonNode value = field(data, name);
        if (!value.isArray() && !value.isNull() && !value.isMissingNode())
            throw new IllegalArgumentException();
        return value;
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
}
