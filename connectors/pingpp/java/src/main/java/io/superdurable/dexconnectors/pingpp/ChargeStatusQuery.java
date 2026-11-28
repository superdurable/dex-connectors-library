// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ChargeStatusQuery implements Query<GetChargeStatusInput, GetChargeStatusOutput> {
    private final PingPPClient client;
    private final QueryDefinition definition;

    ChargeStatusQuery(PingPPClient client) {
        this.client = client;
        definition = PingPPClient.definition("getChargeStatus", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetChargeStatusOutput> invoke(Call call, GetChargeStatusInput input)
            throws InterruptedException {
        if (input == null || !input.chargeId.matches("ch_[a-zA-Z0-9_-]{1,125}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid charge identifier");
        String path = "/v1/charges/" + input.chargeId;
        try (ProviderHttpResponse response = client.send(call, path)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429 || status == 403) return retry(FailureKind.RATE_LIMIT, delay);
            if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
            byte[] body;
            try {
                body = response.readBoundedBody(client.byteLimit());
            } catch (BodyTooLargeException oversized) {
                return failed(
                        "invalidResponse",
                        FailureKind.RESPONSE_TOO_LARGE,
                        "Response exceeded configured limit");
            }
            if (status == 404)
                return failed("notFound", FailureKind.PROVIDER_REJECTION, "Charge was not found");
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 400
                                ? FailureKind.VALIDATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Ping++ rejected the lookup");
            try {
                JsonNode wire =
                        PingPPClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                if (wire == null || !wire.isObject()) throw new IllegalArgumentException();
                if (!field(wire, "id").isTextual()
                        || !input.chargeId.equals(field(wire, "id").textValue())
                        || !"charge".equals(field(wire, "object").textValue()))
                    throw new IllegalArgumentException();
                GetChargeStatusOutput output =
                        new GetChargeStatusOutput(
                                input.chargeId,
                                flag(wire, "paid"),
                                flag(wire, "refunded"),
                                flag(wire, "reversed"),
                                flag(wire, "livemode"));
                return QueryAttempt.branch("fetched", output, Receipt.empty(), null);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (PingPPClient.CredentialFailure invalid) {
            return failed(
                    "defect", FailureKind.AUTHENTICATION, "Connection credentials unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<GetChargeStatusOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetChargeStatusOutput("", false, false, false, false),
                Receipt.empty(),
                new Failure(kind, "pingpp", "getChargeStatus", message));
    }

    private QueryAttempt<GetChargeStatusOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "pingpp", "getChargeStatus", "PingPP request failed"), delay);
    }

    private static JsonNode field(JsonNode wire, String key) {
        JsonNode result = null;
        Iterator<Map.Entry<String, JsonNode>> fields = wire.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> entry = fields.next();
            if (entry.getKey().equalsIgnoreCase(key)) result = entry.getValue();
        }
        if (result == null) throw new IllegalArgumentException();
        return result;
    }

    private static boolean flag(JsonNode wire, String key) {
        JsonNode value = field(wire, key);
        if (!value.isBoolean()) throw new IllegalArgumentException();
        return value.booleanValue();
    }
}
