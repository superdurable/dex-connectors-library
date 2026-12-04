// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sto;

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
    private final STOClient client;
    private final QueryDefinition definition;

    TraceQuery(STOClient client) {
        this.client = client;
        definition = STOClient.definition("queryWaybillTrace", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<WaybillTrace> invoke(Call call, QueryWaybillTraceInput input)
            throws InterruptedException {
        if (input == null || !(STOClient.printable(input.waybillNo, 128)))
            return failed("defect", FailureKind.VALIDATION, "Invalid waybill identifiers");
        try (ProviderHttpResponse response = client.send(call, input)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Waybill query rate limited",
                        STOClient.retryDelay(response));
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking service unavailable",
                        STOClient.retryDelay(response));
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
        } catch (STOClient.CredentialFailure invalid) {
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
                new Failure(kind, "sto", "queryWaybillTrace", message));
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
        return QueryAttempt.retry(new Failure(kind, "sto", "queryWaybillTrace", message), delay);
    }

    private static boolean empty(String text) {
        return text == null || text.isEmpty();
    }

    private static final class Envelope {
        public Boolean success;
        public String errorCode;
        public boolean needRetry;
        public Map<String, List<Scan>> data;
    }

    private static final class Scan {
        public String waybillNo, scanType, opTime, opOrgName;
    }

    private static QueryAttempt<WaybillTrace> decode(Envelope wire, QueryWaybillTraceInput input) {
        if (wire.success == null) return malformed();
        if (!wire.success) {
            if (wire.needRetry
                    || Arrays.asList("S04", "S06", "S07", "S20", "S30", "S69", "S302")
                            .contains(wire.errorCode))
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking gateway reported a temporary failure",
                        Duration.ZERO);
            return rejected();
        }
        if (wire.data == null
                || wire.data.size() > 1
                || (!wire.data.isEmpty() && !wire.data.containsKey(input.waybillNo)))
            return malformed();
        List<Scan> scans = wire.data.get(input.waybillNo);
        if (scans == null) scans = Collections.emptyList();
        if (scans.size() > 1000) return malformed();
        List<WaybillEvent> events = new ArrayList<>();
        for (Scan scan : scans) {
            if (scan == null
                    || (!empty(scan.waybillNo) && !input.waybillNo.equals(scan.waybillNo))
                    || empty(scan.scanType)
                    || empty(scan.opTime)) return malformed();
            events.add(new WaybillEvent(scan.scanType, scan.opTime, scan.opOrgName));
        }
        return QueryAttempt.branch(
                "found", new WaybillTrace(input.waybillNo, events), Receipt.empty());
    }
}
