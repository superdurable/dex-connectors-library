// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class ShopQuery implements Query<GetShopInput, GetShopOutput> {
    private final ShoplazzaClient client;
    private final QueryDefinition definition;

    ShopQuery(ShoplazzaClient client) {
        this.client = client;
        definition = ShoplazzaClient.definition("getShop", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<GetShopOutput> invoke(Call call, GetShopInput input)
            throws InterruptedException {
        try {
            String key = client.resolveToken(call);
            try (ProviderHttpResponse response = client.send(key)) {
                int status = response.getStatusCode();
                Duration delay =
                        ProviderHttp.parseRetryAfter(
                                response.getHeaders().first("Retry-After"), Instant.now());
                if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
                if (status == 408 || status >= 500) return retry(FailureKind.AVAILABILITY, delay);
                if (status != 200)
                    return failed(
                            "providerRejected",
                            FailureKind.PROVIDER_REJECTION,
                            "Provider rejected the store query");
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException tooLarge) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "Store response exceeded byte limit");
                }
                try {
                    JsonNode root =
                            ShoplazzaClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    text(root, "code");
                    text(root, "message");
                    JsonNode data = field(root, "data");
                    JsonNode id = field(data, "id");
                    String name = text(data, "name"),
                            domain = text(data, "domain"),
                            currency = text(data, "currency");
                    if (id == null
                            || !id.isIntegralNumber()
                            || !id.canConvertToLong()
                            || id.longValue() <= 0
                            || blank(name)
                            || blank(domain)
                            || currency.getBytes(java.nio.charset.StandardCharsets.UTF_8).length
                                    != 3) throw new IOException("Invalid Shoplazza metadata");
                    if (name.contains(key) || domain.contains(key) || currency.contains(key))
                        return failed(
                                "defect",
                                FailureKind.AUTHENTICATION,
                                "Provider returned the connection credential");
                    return QueryAttempt.branch(
                            "found",
                            new GetShopOutput(id.longValue(), name, domain, currency),
                            Receipt.empty());
                } catch (IOException malformed) {
                    return failed(
                            "invalidResponse", FailureKind.PROTOCOL, "Invalid store metadata");
                }
            }
        } catch (ShoplazzaClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Store credential unavailable");
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private static boolean blank(String value) {
        return value.codePoints()
                .allMatch(c -> (c >= 9 && c <= 13) || c == 0x85 || Character.isSpaceChar(c));
    }

    private static JsonNode field(JsonNode object, String name) {
        if (object == null || !object.isObject()) return null;
        JsonNode value = null;
        for (Iterator<Map.Entry<String, JsonNode>> fields = object.fields(); fields.hasNext(); ) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) value = field.getValue();
        }
        return value;
    }

    private static String text(JsonNode object, String name) throws IOException {
        JsonNode value = field(object, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("Invalid store metadata field");
        return value.textValue();
    }

    private static QueryAttempt<GetShopOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new GetShopOutput(0, "", "", ""),
                Receipt.empty(),
                new Failure(kind, "shoplazza", "getShop", message));
    }

    private static QueryAttempt<GetShopOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "shoplazza", "getShop", "Store metadata temporarily unavailable"),
                delay);
    }
}
