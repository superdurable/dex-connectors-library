// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.polyv;

import com.fasterxml.jackson.databind.*;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class ChannelQuery implements Query<ListChannelsInput, ListChannelsOutput> {
    private final PolyvClient client;
    private final QueryDefinition definition;

    ChannelQuery(PolyvClient client) {
        this.client = client;
        definition = PolyvClient.definition("listChannels", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<ListChannelsOutput> invoke(Call call, ListChannelsInput input)
            throws InterruptedException {
        PolyvClient.Credentials account;
        try {
            account = client.account(call);
        } catch (PolyvClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Polyv credentials unavailable");
        }
        try (ProviderHttpResponse response = client.list(account)) {
            int status = response.getStatusCode();
            Duration delay =
                    ProviderHttp.parseRetryAfter(
                            response.getHeaders().first("Retry-After"), Instant.now());
            if (status == 429) return retry(FailureKind.RATE_LIMIT, delay);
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
            if (status != 200)
                return failed(
                        "providerRejected",
                        status == 403
                                ? FailureKind.AUTHORIZATION
                                : status == 401
                                        ? FailureKind.AUTHENTICATION
                                        : FailureKind.PROVIDER_REJECTION,
                        "Polyv rejected the lookup");
            try {
                JsonNode wire = PolyvClient.JSON.readTree(new String(body, StandardCharsets.UTF_8));
                return classify(wire, body, account, delay);
            } catch (IOException | IllegalArgumentException malformed) {
                return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid provider response");
            }
        } catch (IOException unavailable) {
            return retry(FailureKind.AVAILABILITY, Duration.ZERO);
        }
    }

    private QueryAttempt<ListChannelsOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new ListChannelsOutput(Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "polyv", "listChannels", message));
    }

    private QueryAttempt<ListChannelsOutput> retry(FailureKind kind, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "polyv", "listChannels", "Polyv request failed"), delay);
    }

    private QueryAttempt<ListChannelsOutput> classify(
            JsonNode wire, byte[] body, PolyvClient.Credentials account, Duration delay)
            throws IOException {
        JsonNode code = field(wire, "code");
        JsonNode message = field(wire, "message");
        if (!code.isIntegralNumber()
                || !code.canConvertToLong()
                || !(message.isMissingNode() || message.isNull() || message.isTextual()))
            throw new IllegalArgumentException();
        if (code.longValue() != 200) {
            String reason = message.asText("");
            if (reason.equals("qps exceeds number of calls"))
                return retry(FailureKind.RATE_LIMIT, delay);
            FailureKind kind = FailureKind.PROVIDER_REJECTION;
            if (reason.equals("invalid signature.") || reason.equals("need to login"))
                kind = FailureKind.AUTHENTICATION;
            if (reason.equals("access forbidden")) kind = FailureKind.AUTHORIZATION;
            return failed("providerRejected", kind, "Polyv rejected the signed request");
        }
        ChannelEnvelope envelope = CHANNELS.readValue(body, ChannelEnvelope.class);
        if (envelope.data == null || envelope.data.channels == null)
            throw new IllegalArgumentException();
        for (String id : envelope.data.channels) {
            if (id == null || !id.matches("[0-9]{1,64}")) throw new IllegalArgumentException();
            if (account.reflectedIn(id))
                return failed(
                        "defect",
                        FailureKind.AUTHENTICATION,
                        "Provider returned the connection credential");
        }
        return QueryAttempt.branch(
                "listed", new ListChannelsOutput(envelope.data.channels), Receipt.empty(), null);
    }

    private static final ObjectMapper CHANNELS =
            com.fasterxml.jackson.databind.json.JsonMapper.builder()
                    .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                    .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
                    .build();

    private static final class ChannelEnvelope {
        public ChannelPage data;
    }

    private static final class ChannelPage {
        @com.fasterxml.jackson.databind.annotation.JsonDeserialize(
                contentUsing = ChannelIdentifier.class)
        public List<String> channels;
    }

    private static final class ChannelIdentifier extends JsonDeserializer<String> {
        @Override
        public String deserialize(
                com.fasterxml.jackson.core.JsonParser parser, DeserializationContext context)
                throws IOException {
            if (!parser.hasToken(com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                    && !parser.hasToken(com.fasterxml.jackson.core.JsonToken.VALUE_NUMBER_INT)) {
                parser.skipChildren();
                return null;
            }
            return parser.getText();
        }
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
