// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.cainiao;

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
    private final CainiaoClient client;
    private final QueryDefinition definition;

    TraceQuery(CainiaoClient client) {
        this.client = client;
        definition = CainiaoClient.definition("queryWaybillTrace", QueryDefinition.class);
        definition.validate();
    }

    @Override
    public QueryDefinition definition() {
        return definition;
    }

    @Override
    public QueryAttempt<WaybillTrace> invoke(Call call, QueryWaybillTraceInput input)
            throws InterruptedException {
        if (input == null
                || !(CainiaoClient.printable(input.carrierCode, 32)
                        && CainiaoClient.printable(input.waybillCode, 128)))
            return failed("defect", FailureKind.VALIDATION, "Invalid waybill identifiers");
        try (ProviderHttpResponse response = client.send(call, input)) {
            int status = response.getStatusCode();
            if (status == 429)
                return retry(
                        FailureKind.RATE_LIMIT,
                        "Waybill query rate limited",
                        client.retryDelay(response));
            if (status == 408 || status >= 500)
                return retry(
                        FailureKind.AVAILABILITY,
                        "Tracking service unavailable",
                        client.retryDelay(response));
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
        } catch (CainiaoClient.CredentialFailure invalid) {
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
                new WaybillTrace("", "", Collections.emptyList()),
                Receipt.empty(),
                new Failure(kind, "cainiao", "queryWaybillTrace", message));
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
                new Failure(kind, "cainiao", "queryWaybillTrace", message), delay);
    }

    private static boolean empty(String text) {
        return text == null || text.isEmpty();
    }

    private static final class Envelope {
        public ProviderError error_response;
        public History cainiao_waybill_logisticstrace_get_response;
    }

    private static final class ProviderError {
        public JsonNode code;
        public String msg, sub_code;
    }

    private static final class History {
        public HistoryList logistics_detail_dto_list;
    }

    private static final class HistoryList {
        public List<WaybillEvent> logistics_detail_dto;
    }

    private static QueryAttempt<WaybillTrace> decode(Envelope wire, QueryWaybillTraceInput input) {
        History success = wire.cainiao_waybill_logisticstrace_get_response;
        if (wire.error_response != null) {
            JsonNode code = wire.error_response.code;
            if (success != null
                    || code == null
                    || !(code.isNumber()
                            || (code.isTextual()
                                    && code.textValue()
                                            .matches(
                                                    "-?(0|[1-9][0-9]*)([.][0-9]+)?([eE][+-]?[0-9]+)?"))))
                return malformed();
            return rejected();
        }
        if (success == null || success.logistics_detail_dto_list == null) return malformed();
        List<WaybillEvent> events = success.logistics_detail_dto_list.logistics_detail_dto;
        if (events == null || events.size() > 1000) return malformed();
        for (WaybillEvent event : events)
            if (event == null
                    || empty(event.action)
                    || empty(event.description)
                    || empty(event.time)) return malformed();
        return QueryAttempt.branch(
                "found",
                new WaybillTrace(input.carrierCode, input.waybillCode, events),
                Receipt.empty());
    }
}
