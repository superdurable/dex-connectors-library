// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import java.io.IOException;
import java.util.Objects;

/** A validated, credential-free text generation request. Each send performs one provider POST. */
public final class GenerationExchange {
    /** Selects the wire protocol and the supported generation settings. */
    public enum Protocol {
        /** OpenAI Responses or a compatible gateway. */
        RESPONSES,
        /** OpenAI-compatible Chat Completions gateway. */
        CHAT_GATEWAY,
        /** Claude's native Messages API. */
        CLAUDE,
        /** Anthropic-compatible Messages gateway. */
        MESSAGES_GATEWAY
    }

    private static final ObjectMapper JSON = new ObjectMapper();
    private final Protocol protocol;
    private final String url;
    private final byte[] body;
    private final String workspace;
    private final boolean requestsStream;

    private GenerationExchange(
            Protocol protocol, String url, byte[] body, String workspace, boolean requestsStream) {
        this.protocol = protocol;
        this.url = url;
        this.body = body;
        this.workspace = workspace;
        this.requestsStream = requestsStream;
    }

    /**
     * Encode a request using the resolved connection base URL, model and optional Claude workspace
     * ID.
     */
    public static GenerationExchange prepare(
            Protocol protocol,
            String baseUrl,
            String connectionModel,
            String workspaceId,
            TextGenerationRequest input) {
        Objects.requireNonNull(protocol);
        String base = ProviderHttp.validateBaseUrl(baseUrl);
        String workspace = workspaceId == null ? "" : workspaceId.trim();
        if (!workspace.isEmpty()
                && (protocol != Protocol.CLAUDE || !workspace.matches("wrkspc_[a-zA-Z0-9]{1,128}")))
            throw new IllegalArgumentException(
                    "invalid Anthropic workspace ID for this connection");
        ObjectNode payload;
        String path;
        if (protocol == Protocol.RESPONSES) {
            payload = ResponsesRequest.encode(input, connectionModel);
            path = "/responses";
        } else if (protocol == Protocol.CHAT_GATEWAY) {
            path = "/chat/completions";
            payload = ChatCompletions.encode(input, connectionModel);
        } else {
            payload =
                    MessagesRequest.encode(
                            input,
                            connectionModel,
                            protocol == Protocol.CLAUDE
                                    ? MessagesRequest.Provider.ANTHROPIC
                                    : MessagesRequest.Provider.COMPATIBLE);
            path = "/v1/messages";
        }
        try {
            return new GenerationExchange(
                    protocol,
                    base + path,
                    JSON.writeValueAsBytes(payload),
                    workspace,
                    payload.path("stream").asBoolean(false));
        } catch (IOException error) {
            throw new IllegalArgumentException("invalid provider request body");
        }
    }

    /**
     * Attach a header-safe credential and send once. The caller owns the returned response and
     * inspects status and headers before decoding a success or classifying an error.
     */
    public ProviderHttpResponse send(ProviderHttpTransport transport, String credential)
            throws IOException {
        if (!ProviderHttp.isHeaderSafeCredential(credential))
            throw new IllegalArgumentException("invalid provider credential");
        ProviderHttpRequest.Builder request =
                ProviderHttpRequest.newBuilder("POST", url)
                        .header("Content-Type", "application/json")
                        .header("Accept", requestsStream ? "text/event-stream" : "application/json")
                        .header("Authorization", "Bearer " + credential)
                        .body(body);
        if (protocol == Protocol.CLAUDE || protocol == Protocol.MESSAGES_GATEWAY)
            request.header("anthropic-version", "2023-06-01");
        if (!workspace.isEmpty()) request.header("anthropic-workspace-id", workspace);
        return transport.send(request.build());
    }

    /**
     * Decode a successful response and release the connection on every path. Gateways can return
     * JSON even when the request advertised streaming. Limits count bytes.
     */
    public ResponsesDecoder.Result decodeSuccess(
            ProviderHttpResponse response,
            long maximumBytes,
            int maximumEventBytes,
            ResponsesDecoder.DeltaWriter writer)
            throws IOException {
        if (response.getStatusCode() < 200 || response.getStatusCode() >= 300) {
            response.close();
            throw new IOException("expected a successful provider response");
        }
        if (requestsStream && response.isEventStream()) {
            try {
                ServerSentEventReader events = response.events(maximumBytes, maximumEventBytes);
                if (protocol == Protocol.CHAT_GATEWAY)
                    return ChatCompletions.decodeStream(
                            events, writer, "/error/type", "/error/code");
                return protocol == Protocol.RESPONSES
                        ? ResponsesDecoder.decodeStream(events, writer)
                        : MessagesDecoder.decodeStream(events, writer);
            } finally {
                response.close();
            }
        }
        byte[] bytes = response.readBoundedBody(maximumBytes);
        if (protocol == Protocol.CHAT_GATEWAY)
            return ChatCompletions.decodeBody(bytes, "/error/type", "/error/code");
        return protocol == Protocol.RESPONSES
                ? ResponsesDecoder.decodeBody(bytes)
                : MessagesDecoder.decodeBody(bytes);
    }
}
