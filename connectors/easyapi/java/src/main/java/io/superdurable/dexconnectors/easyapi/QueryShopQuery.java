// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

final class QueryShopQuery implements Query<QueryShopInput, ShopResult> {
    private final EasyAPIClient client;
    private static final ShopResult EMPTY = new ShopResult(0, "", 0, "");
    private final QueryDefinition definition =
            EasyAPIClient.definition("queryShop", QueryDefinition.class);

    QueryShopQuery(EasyAPIClient client) {
        this.client = client;
        definition.validate();
    }

    public final QueryDefinition definition() {
        return definition;
    }

    public QueryAttempt<ShopResult> invoke(Call call, QueryShopInput input)
            throws InterruptedException {
        if (input == null
                || input.taxNumber == null
                || !input.taxNumber.matches("[0-9A-Z]{15}|[0-9A-Z]{17,20}"))
            return failed("defect", FailureKind.VALIDATION, "EasyAPI requires a valid tax number");
        try {
            EasyAPICredentials credentials = client.resolveCredentials(call);
            try (ProviderHttpResponse response = client.send(credentials, input.taxNumber)) {
                int status = response.getStatusCode();
                if (status == 429 || status == 408 || status >= 500) {
                    Duration delay =
                            ProviderHttp.parseRetryAfter(
                                    response.getHeaders().first("Retry-After"), Instant.now());
                    return status == 429
                            ? retry(
                                    FailureKind.RATE_LIMIT,
                                    "EasyAPI rate limited the request",
                                    delay)
                            : retry(
                                    FailureKind.AVAILABILITY,
                                    "EasyAPI shop service is temporarily unavailable",
                                    delay);
                }
                byte[] body;
                try {
                    body = response.readBoundedBody(client.byteLimit());
                } catch (BodyTooLargeException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.RESPONSE_TOO_LARGE,
                            "EasyAPI response exceeded the configured limit");
                } catch (IOException e) {
                    return retry(
                            FailureKind.AVAILABILITY,
                            "EasyAPI response was interrupted",
                            Duration.ZERO);
                }
                if (status != 200) {
                    FailureKind kind;
                    switch (status) {
                        case 401:
                            kind = FailureKind.AUTHENTICATION;
                            break;
                        case 403:
                            kind = FailureKind.AUTHORIZATION;
                            break;
                        case 400:
                        case 404:
                        case 412:
                            kind = FailureKind.VALIDATION;
                            break;
                        default:
                            kind = FailureKind.PROVIDER_REJECTION;
                    }
                    return failed("providerRejected", kind, "EasyAPI rejected company query");
                }
                try {
                    JsonNode root =
                            EasyAPIClient.JSON.readTree(
                                    new String(body, java.nio.charset.StandardCharsets.UTF_8));
                    return decode(root, credentials, input.taxNumber);
                } catch (IOException e) {
                    return failed(
                            "invalidResponse",
                            FailureKind.PROTOCOL,
                            "EasyAPI returned invalid shop data");
                }
            }
        } catch (EasyAPIClient.CredentialFailure missing) {
            return failed("defect", FailureKind.AUTHENTICATION, missing.getMessage());
        } catch (IOException interrupted) {
            return retry(FailureKind.AVAILABILITY, "EasyAPI shop request failed", Duration.ZERO);
        }
    }

    private QueryAttempt<ShopResult> failed(String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch, EMPTY, Receipt.empty(), new Failure(kind, "easyapi", "queryShop", message));
    }

    private QueryAttempt<ShopResult> retry(FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "easyapi", "queryShop", message), delay);
    }

    private QueryAttempt<ShopResult> decode(
            JsonNode root, EasyAPICredentials credentials, String taxNumber) throws IOException {
        if (root == null || !root.isObject()) throw new IOException("invalid response");
        Long code = integer(root, "code");
        if (code == null) throw new IOException("missing response code");
        JsonNode content = field(root, "content");
        if (content != null && !content.isNull() && !content.isObject())
            throw new IOException("invalid company");
        Long id = integer(content, "shopId"), state = integer(content, "apiState");
        String name = text(content, "name"), endTime = text(content, "endTime");
        if (code != 1)
            return failed(
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "EasyAPI rejected company query");
        if (id == null
                || id <= 0
                || state == null
                || state < -1
                || state > 1
                || name.isEmpty()
                || name.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 256
                || endTime.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 32)
            throw new IOException("invalid company");
        for (String privateValue :
                Arrays.asList(
                        credentials.appKey.reveal(), credentials.appSecret.reveal(), taxNumber)) {
            if (name.contains(privateValue) || endTime.contains(privateValue))
                throw new IOException("private data in result");
        }
        return QueryAttempt.branch(
                "found", new ShopResult(id, name, state, endTime), Receipt.empty());
    }

    private static Long integer(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return null;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IOException("invalid integer");
        return value.longValue();
    }

    private static String text(JsonNode fields, String name) throws IOException {
        JsonNode value = field(fields, name);
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IOException("invalid provider field");
        return value.textValue();
    }

    private static JsonNode field(JsonNode fields, String name) {
        if (fields == null || !fields.isObject()) return null;
        JsonNode value = null;
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> entry = entries.next();
            if (entry.getKey().equalsIgnoreCase(name)) value = entry.getValue();
        }
        return value;
    }
}
