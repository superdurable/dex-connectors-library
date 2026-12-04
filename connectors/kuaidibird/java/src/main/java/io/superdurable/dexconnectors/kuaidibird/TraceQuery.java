// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kuaidibird;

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
    private final KuaidiBirdClient client;
    private final QueryDefinition definition;

    TraceQuery(KuaidiBirdClient client) {
        this.client = client;
        definition = KuaidiBirdClient.definition("queryTracking", QueryDefinition.class);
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
                || !input.carrierCode.matches("[A-Z][A-Z0-9]{1,19}")
                || !input.trackingNumber.matches("[A-Za-z0-9_-]{6,30}"))
            return failed("defect", FailureKind.VALIDATION, "Invalid carrier or tracking input");
        Credentials account;
        try {
            account = client.account(call);
        } catch (KuaidiBirdClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Tracking credentials unavailable");
        }
        try (ProviderHttpResponse response = client.send(account, input)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Waybill query rate limited",
                        KuaidiBirdClient.retryDelay(response));
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking service unavailable",
                        KuaidiBirdClient.retryDelay(response));
            byte[] body = response.readBoundedBody(client.byteLimit());
            try {
                Envelope wire =
                        WIRE.readValue(new String(body, StandardCharsets.UTF_8), Envelope.class);
                return decode(wire == null ? new Envelope() : wire, input, account, status);
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Tracking response exceeded size limit");
        } catch (IOException transport) {
            return retry(FailureKind.AVAILABILITY, "Tracking request interrupted", Duration.ZERO);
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
                new Failure(kind, "kuaidibird", "queryTracking", message));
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
        return QueryAttempt.retry(new Failure(kind, "kuaidibird", "queryTracking", message), delay);
    }

    private static boolean empty(String text) {
        return text == null || text.isEmpty();
    }

    static final class Envelope {
        public Boolean Success;
        public String EBusinessID, ShipperCode, LogisticCode;

        @com.fasterxml.jackson.databind.annotation.JsonDeserialize(using = StateCode.class)
        public String State;

        public List<Event> Traces;
    }

    static final class Event {
        public String AcceptTime, AcceptStation;
    }

    static final class StateCode extends JsonDeserializer<String> {
        @Override
        public String deserialize(
                com.fasterxml.jackson.core.JsonParser parser, DeserializationContext context)
                throws IOException {
            if (parser.currentToken().isNumeric()
                    || parser.currentToken() == com.fasterxml.jackson.core.JsonToken.VALUE_STRING)
                return parser.getText();
            parser.skipChildren();
            return "";
        }
    }

    private QueryAttempt<QueryTrackingOutput> decode(
            Envelope wire, QueryTrackingInput input, Credentials account, int status) {
        if (wire.Success == null) return malformed();
        if (status != 200 || !wire.Success) return rejected();
        if (!account.businessId.reveal().equals(wire.EBusinessID)
                || !input.carrierCode.equals(wire.ShipperCode)
                || !input.trackingNumber.equals(wire.LogisticCode)
                || empty(wire.State)
                || wire.Traces == null) return malformed();
        List<TrackingEvent> events = new ArrayList<>();
        for (Event entry : wire.Traces) {
            if (entry == null || empty(entry.AcceptTime) || empty(entry.AcceptStation))
                return malformed();
            events.add(new TrackingEvent(entry.AcceptTime, entry.AcceptStation));
        }
        return QueryAttempt.branch(
                "retrieved",
                new QueryTrackingOutput(wire.ShipperCode, wire.LogisticCode, wire.State, events),
                Receipt.empty());
    }
}
