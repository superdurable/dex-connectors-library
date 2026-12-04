// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidi100;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.cfg.*;
import com.fasterxml.jackson.databind.type.LogicalType;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;

final class TraceQuery implements Query<QueryTrackingInput, QueryTrackingOutput> {
    private static final ObjectMapper WIRE = reader();
    private final Kuaidi100Client client;
    private final QueryDefinition definition;

    TraceQuery(Kuaidi100Client client) {
        this.client = client;
        definition = Kuaidi100Client.definition("queryTracking", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<QueryTrackingOutput> invoke(Call call, QueryTrackingInput input)
            throws InterruptedException {
        if (input == null
                || !input.carrierCode.matches("[a-z][a-z0-9_]{0,31}")
                || !input.trackingNumber.matches("[A-Za-z0-9_-]{6,32}")
                || (!input.phone.isEmpty() && !input.phone.matches("[0-9+*#-]{4,32}")))
            return failed("defect", FailureKind.VALIDATION, "Invalid carrier or tracking input");
        Credentials account;
        try {
            account = client.account(call);
        } catch (Kuaidi100Client.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Tracking credentials unavailable");
        }
        try (ProviderHttpResponse response = client.send(account, input)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Waybill query rate limited",
                        Duration.ofMinutes(30));
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking service unavailable",
                        Duration.ofMinutes(30));
            byte[] body = response.readBoundedBody(client.byteLimit());
            try {
                Envelope wire =
                        WIRE.readValue(new String(body, StandardCharsets.UTF_8), Envelope.class);
                return decode(wire == null ? new Envelope() : wire, input, status);
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Tracking response exceeded size limit");
        } catch (IOException transport) {
            return retry(
                    FailureKind.AVAILABILITY,
                    "Tracking request interrupted",
                    Duration.ofMinutes(30));
        }
    }

    private static ObjectMapper reader() {
        ObjectMapper mapper =
                com.fasterxml.jackson.databind.json.JsonMapper.builder()
                        .enable(MapperFeature.ACCEPT_CASE_INSENSITIVE_PROPERTIES)
                        .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
                        .disable(
                                DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES,
                                DeserializationFeature.ACCEPT_FLOAT_AS_INT)
                        .build();
        for (CoercionInputShape shape :
                Arrays.asList(
                        CoercionInputShape.Integer,
                        CoercionInputShape.Float,
                        CoercionInputShape.Boolean))
            mapper.coercionConfigFor(LogicalType.Textual).setCoercion(shape, CoercionAction.Fail);
        for (LogicalType type : Arrays.asList(LogicalType.Boolean, LogicalType.Integer)) {
            mapper.coercionConfigFor(type)
                    .setCoercion(CoercionInputShape.String, CoercionAction.Fail)
                    .setCoercion(CoercionInputShape.EmptyString, CoercionAction.Fail);
        }
        mapper.coercionConfigFor(LogicalType.Boolean)
                .setCoercion(CoercionInputShape.Integer, CoercionAction.Fail);
        return mapper;
    }

    private static QueryAttempt<QueryTrackingOutput> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new QueryTrackingOutput("", "", "", Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "kuaidi100", "queryTracking", message));
    }

    private static QueryAttempt<QueryTrackingOutput> malformed() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid tracking response");
    }

    private static QueryAttempt<QueryTrackingOutput> rejected() {
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Provider rejected the waybill query");
    }

    private static QueryAttempt<QueryTrackingOutput> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(new Failure(kind, "kuaidi100", "queryTracking", message), delay);
    }

    private static boolean empty(String text) {
        return text == null || text.isEmpty();
    }

    static final class Envelope {
        public Boolean result;
        public String returnCode, state, status, com, nu;
        public List<Event> data;
    }

    static final class Event {
        public String time, context;
    }

    private QueryAttempt<QueryTrackingOutput> decode(
            Envelope wire, QueryTrackingInput input, int status) {
        if (Boolean.FALSE.equals(wire.result)) {
            String code = wire.returnCode == null ? "" : wire.returnCode;
            switch (code) {
                case "501":
                case "502":
                    return retry(
                            FailureKind.AVAILABILITY,
                            "Provider temporarily unavailable",
                            Duration.ofMinutes(30));
                case "504":
                    return failed(
                            "providerRejected",
                            FailureKind.RATE_LIMIT,
                            "Waybill query limit reached");
                case "503":
                case "601":
                    return failed(
                            "providerRejected",
                            FailureKind.AUTHENTICATION,
                            "Provider rejected tracking credentials");
                default:
                    return rejected();
            }
        }
        if (status != 200) return rejected();
        if (!"200".equals(wire.status)
                || !input.carrierCode.equals(wire.com)
                || !input.trackingNumber.equals(wire.nu)
                || empty(wire.state)
                || wire.data == null) return malformed();
        List<TrackingEvent> events = new ArrayList<>();
        for (Event entry : wire.data) {
            if (entry == null || empty(entry.time) || empty(entry.context)) return malformed();
            events.add(new TrackingEvent(entry.time, entry.context));
        }
        return QueryAttempt.branch(
                "retrieved",
                new QueryTrackingOutput(wire.com, wire.nu, wire.state, events),
                Receipt.empty());
    }
}
