// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.util.*;

/**
 * Reusable provider connection. Credentials are supplied independently on each generation attempt.
 */
public final class GenerationConnection {
    private final String provider, baseUrl, model, workspace;
    private final GenerationExchange.Protocol protocol;
    private final ProviderHttpTransport http;
    private final long maximumBytes;

    private GenerationConnection(JsonNode fields) {
        this(fields, null);
    }

    /** A non-null transport replaces the provider HTTP client, as conformance replay requires. */
    GenerationConnection(JsonNode fields, ProviderHttpTransport transport) {
        if (fields == null || !fields.isObject()) throw invalid();
        Set<String> allowed =
                new HashSet<>(
                        Arrays.asList(
                                "provider",
                                "model",
                                "region",
                                "baseUrl",
                                "maxResponseBytes",
                                "anthropicWorkspaceId",
                                "openaiCompatibleApi",
                                "models",
                                "modelContextWindowTokens"));
        fields.fieldNames()
                .forEachRemaining(
                        name -> {
                            if (!allowed.contains(name)) throw invalid();
                        });
        provider = text(fields, "provider");
        String region = text(fields, "region"),
                api = text(fields, "openaiCompatibleApi"),
                base = text(fields, "baseUrl"),
                configuredModel = text(fields, "model");
        List<String> models = strings(fields, "models"),
                windows = strings(fields, "modelContextWindowTokens");
        JsonNode limit = fields.get("maxResponseBytes");
        if (limit != null
                && (!limit.isIntegralNumber()
                        || !limit.canConvertToLong()
                        || limit.longValue() < 0)) throw invalid();
        long bytes = limit == null ? 0 : limit.longValue();
        if (provider.equals("openai-compatible") || provider.equals("anthropic-compatible")) {
            if (!region.isEmpty() && !region.equals("global"))
                throw new IllegalArgumentException("gateway requires the global region");
            Gateway gateway =
                    Gateway.resolve(provider, base, configuredModel, api, models, windows);
            protocol = gateway.protocol;
            baseUrl = gateway.baseUrl;
            model = gateway.model;
            http = transport != null ? transport : gateway.httpClient();
            maximumBytes = bytes == 0 ? 8L << 20 : bytes;
        } else {
            if (!base.isEmpty() || (!api.isEmpty() && !api.equals("chat-completions")))
                throw new IllegalArgumentException(
                        "custom endpoint settings require a compatible gateway");
            NamedProvider named =
                    NamedProvider.resolve(
                            provider, region, configuredModel, bytes, models, windows);
            protocol = named.protocol;
            baseUrl = named.baseUrl;
            model = named.model;
            maximumBytes = named.maxResponseBytes;
            http =
                    transport != null
                            ? transport
                            : new ProviderHttpClient(named.requestTimeout, AddressPolicy.PUBLIC_HTTPS);
        }
        workspace =
                GenerationExchange.validateWorkspace(
                        protocol, text(fields, "anthropicWorkspaceId"));
    }

    /**
     * Validate the manifest configuration and create a transport without contacting the provider.
     */
    public static GenerationConnection fromConfiguration(JsonNode fields) {
        return new GenerationConnection(fields);
    }

    /**
     * Generate text with the current credential and stream writer. Local validation selects defect
     * before dispatch.
     */
    public QueryAttempt<TextGenerationResponse> generateText(
            TextGenerationRequest request,
            String credential,
            Receipt receipt,
            ResponsesDecoder.DeltaWriter writer) {
        return invokeWithCredential(request, () -> credential, receipt, writer);
    }

    interface CurrentCredential<E extends Exception> {
        String resolve() throws E;
    }

    String provider() {
        return provider;
    }

    <E extends Exception> QueryAttempt<TextGenerationResponse> invokeWithCredential(
            TextGenerationRequest request,
            CurrentCredential<E> credentials,
            Receipt receipt,
            ResponsesDecoder.DeltaWriter writer)
            throws E {
        Receipt attemptReceipt = receipt.toBuilder().provider(provider).build();
        String selected;
        try {
            selected =
                    (protocol == GenerationExchange.Protocol.GEMINI
                                    ? ModelIdRule.PATH_SEGMENT
                                    : ModelIdRule.BODY)
                            .resolve(request.model, model);
        } catch (IllegalArgumentException invalid) {
            return new GenerationOutcome("", attemptReceipt)
                    .defect(FailureKind.VALIDATION, invalid.getMessage());
        }
        GenerationOutcome outcome = new GenerationOutcome(selected, attemptReceipt);
        GenerationExchange exchange;
        try {
            exchange = GenerationExchange.prepare(protocol, baseUrl, selected, workspace, request);
        } catch (IllegalArgumentException invalid) {
            return outcome.defect(FailureKind.VALIDATION, invalid.getMessage());
        }
        String credential = credentials.resolve();
        if (credential == null)
            return outcome.defect(
                    FailureKind.AUTHENTICATION, "connection credentials are unavailable");
        return outcome.execute(exchange, http, request, credential, maximumBytes, 1 << 20, writer);
    }

    private static String text(JsonNode fields, String name) {
        JsonNode value = fields.get(name);
        if (value == null) return "";
        if (!value.isTextual()) throw invalid();
        return value.textValue();
    }

    private static List<String> strings(JsonNode fields, String name) {
        JsonNode value = fields.get(name);
        if (value == null) return Collections.emptyList();
        if (!value.isArray()) throw invalid();
        List<String> result = new ArrayList<>();
        for (JsonNode entry : value) {
            if (!entry.isTextual()) throw invalid();
            result.add(entry.textValue());
        }
        return result;
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("invalid LLM connection configuration field");
    }
}
