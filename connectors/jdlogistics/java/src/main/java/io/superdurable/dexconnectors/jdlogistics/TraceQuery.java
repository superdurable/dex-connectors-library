// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jdlogistics;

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

final class TraceQuery implements Query<QueryWaybillTraceInput, WaybillTrace> {
    private static final ObjectMapper WIRE = reader();
    private final JDLogisticsClient client;
    private final QueryDefinition definition;

    TraceQuery(JDLogisticsClient client) {
        this.client = client;
        definition = JDLogisticsClient.definition("queryWaybillTrace", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<WaybillTrace> invoke(Call call, QueryWaybillTraceInput input)
            throws InterruptedException {
        if (input == null || !(JDLogisticsClient.printable(input.waybillNo, 100)))
            return failed("defect", FailureKind.VALIDATION, "Invalid waybill identifiers");
        try (ProviderHttpResponse response = client.send(call, input)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Waybill query rate limited",
                        JDLogisticsClient.retryDelay(response));
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking service unavailable",
                        JDLogisticsClient.retryDelay(response));
            byte[] body = response.readBoundedBody(client.byteLimit());
            if (status != 200) return rejected();
            try {
                String text =
                        StandardCharsets.UTF_8
                                .newDecoder()
                                .decode(ByteBuffer.wrap(body))
                                .toString();
                Envelope wire = WIRE.readValue(text, Envelope.class);
                if (wire == null) return malformed();
                return decode(wire, input);
            } catch (IOException invalid) {
                return malformed();
            }
        } catch (JDLogisticsClient.CredentialFailure invalid) {
            return failed("defect", FailureKind.AUTHENTICATION, "Tracking credentials unavailable");
        } catch (BodyTooLargeException oversized) {
            return failed(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Tracking response exceeded size limit");
        } catch (IOException transport) {
            return retry(FailureKind.TRANSPORT, "Tracking request interrupted", Duration.ZERO);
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

    private static QueryAttempt<WaybillTrace> failed(
            String branch, FailureKind kind, String message) {
        return QueryAttempt.branch(
                branch,
                new WaybillTrace("", Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "jdlogistics", "queryWaybillTrace", message));
    }

    private static QueryAttempt<WaybillTrace> malformed() {
        return failed("invalidResponse", FailureKind.PROTOCOL, "Invalid tracking response");
    }

    private static QueryAttempt<WaybillTrace> rejected() {
        return failed(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Provider rejected the waybill query");
    }

    private static QueryAttempt<WaybillTrace> retry(
            FailureKind kind, String message, Duration delay) {
        return QueryAttempt.retry(
                new Failure(kind, "jdlogistics", "queryWaybillTrace", message), delay);
    }

    private static boolean empty(String text) {
        return text == null || text.isEmpty();
    }

    private static final class Envelope {
        public Boolean success;
        public Long code;
        public History data;
    }

    private static final class History {
        public List<Scan> traceDetails;
    }

    private static final class Scan {
        public String waybillCode, state, categoryName, operationTime;
    }

    private static QueryAttempt<WaybillTrace> decode(Envelope wire, QueryWaybillTraceInput input) {
        if (wire.success == null || wire.code == null) return malformed();
        if (!wire.success || wire.code != 0) {
            if (wire.code >= 4000 && wire.code < 5000)
                return retry(
                        FailureKind.AVAILABILITY, "Tracking service unavailable", Duration.ZERO);
            return rejected();
        }
        if (wire.data == null) return malformed();
        List<Scan> scans = wire.data.traceDetails;
        if (scans == null) scans = Collections.emptyList();
        if (scans.size() > 1000) return malformed();
        List<WaybillEvent> events = new ArrayList<>();
        for (Scan scan : scans) {
            if (scan == null
                    || (!empty(scan.waybillCode) && !input.waybillNo.equals(scan.waybillCode))
                    || empty(scan.state)
                    || empty(scan.operationTime)) return malformed();
            events.add(new WaybillEvent(scan.state, scan.categoryName, scan.operationTime));
        }
        return QueryAttempt.branch(
                "found", new WaybillTrace(input.waybillNo, events), Receipt.empty());
    }
}
