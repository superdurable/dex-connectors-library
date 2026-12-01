// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;
import io.superdurable.dexconnectors.sdk.textgen.Usage;

import java.io.IOException;
import java.util.Objects;

/** A validated, credential-free text generation request. Each send performs one provider POST. */
public final class GenerationExchange {
    /** Selects the wire protocol and the supported generation settings. */
    public enum Protocol {
        /** OpenAI Responses or a compatible gateway. */
        RESPONSES,
        /** Google Gemini generateContent API. */
        GEMINI,
        /** OpenAI-compatible Chat Completions gateway. */
        CHAT_GATEWAY(ChatProvider.GATEWAY),
        /** The DEEPSEEK Chat Completions API. */
        DEEPSEEK(ChatProvider.DEEPSEEK),
        /** The META Chat Completions API. */
        META(ChatProvider.META),
        /** The MISTRAL Chat Completions API. */
        MISTRAL(ChatProvider.MISTRAL),
        /** The KIMI Chat Completions API. */
        KIMI(ChatProvider.KIMI),
        /** The XAI Chat Completions API. */
        XAI(ChatProvider.XAI),
        /** The QWEN Chat Completions API. */
        QWEN(ChatProvider.QWEN),

        /** Claude's native Messages API. */
        CLAUDE,
        /** Anthropic-compatible Messages gateway. */
        MESSAGES_GATEWAY;
        final ChatProvider chat;

        Protocol() {
            this(null);
        }

        Protocol(ChatProvider chat) {
            this.chat = chat;
        }
    }

    private static final ObjectMapper JSON = new ObjectMapper();
    final Protocol protocol;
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
        String workspace = validateWorkspace(protocol, workspaceId);
        ObjectNode payload;
        String path;
        if (protocol == Protocol.RESPONSES) {
            payload = ResponsesRequest.encode(input, connectionModel);
            path = "/responses";
        } else if (protocol == Protocol.GEMINI) {
            String model =
                    io.superdurable.dexconnectors.sdk.textgen.ModelIdRule.PATH_SEGMENT.resolve(
                            input.model, connectionModel);
            path = "/models/" + model + ":generateContent";
            payload = GeminiGenerateContent.encode(input, model);
        } else if (protocol.chat != null) {
            path =
                    protocol.chat == ChatProvider.META
                            ? "/v1/chat/completions"
                            : "/chat/completions";
            payload = ChatCompletions.encode(input, connectionModel, protocol.chat);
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
                        .body(body);
        if (protocol == Protocol.GEMINI) request.header("x-goog-api-key", credential);
        else request.header("Authorization", "Bearer " + credential);
        if (protocol == Protocol.CLAUDE || protocol == Protocol.MESSAGES_GATEWAY)
            request.header("anthropic-version", "2023-06-01");
        if (!workspace.isEmpty()) request.header("anthropic-workspace-id", workspace);
        return transport.send(request.build());
    }

    boolean isEventStream(ProviderHttpResponse response) {
        return requestsStream && response.isEventStream();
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
        if (isEventStream(response)) {
            try {
                ServerSentEventReader events = response.events(maximumBytes, maximumEventBytes);
                if (protocol.chat != null)
                    return completeChatUsage(
                            ChatCompletions.decodeStream(
                                    events, writer, protocol.chat.errorPaths()));
                return protocol == Protocol.RESPONSES
                        ? ResponsesDecoder.decodeStream(events, writer)
                        : MessagesDecoder.decodeStream(events, writer);
            } finally {
                response.close();
            }
        }
        byte[] bytes = response.readBoundedBody(maximumBytes);
        if (protocol == Protocol.GEMINI) return GeminiGenerateContent.decodeBody(bytes);
        if (protocol.chat != null)
            return completeChatUsage(ChatCompletions.decodeBody(bytes, protocol.chat.errorPaths()));
        return protocol == Protocol.RESPONSES
                ? ResponsesDecoder.decodeBody(bytes)
                : MessagesDecoder.decodeBody(bytes);
    }

    private ResponsesDecoder.Result completeChatUsage(ResponsesDecoder.Result result) {
        if (protocol.chat != ChatProvider.XAI) return result;
        Usage u = result.usage;
        if (u.reasoningTokens <= 0
                || u.outputTokens < 0
                || u.reasoningTokens > Long.MAX_VALUE - u.outputTokens) return result;
        if (u.totalTokens > 0
                && u.totalTokens >= u.inputTokens
                && u.totalTokens - u.inputTokens == u.outputTokens) return result;
        return new ResponsesDecoder.Result(
                result.text,
                result.servedModel,
                result.responseId,
                result.providerFinishReason,
                result.isRefusal,
                new Usage(
                        u.inputTokens,
                        u.cachedInputTokens,
                        u.outputTokens + u.reasoningTokens,
                        u.reasoningTokens,
                        u.totalTokens));
    }

    static String validateWorkspace(Protocol protocol, String workspaceId) {
        String workspace = workspaceId == null ? "" : workspaceId.replaceAll("(?U)^\\s+|\\s+$", "");
        if (!workspace.isEmpty()
                && (protocol != Protocol.CLAUDE || !workspace.matches("wrkspc_[a-zA-Z0-9]{1,128}")))
            throw new IllegalArgumentException(
                    "invalid Anthropic workspace ID for this connection");
        return workspace;
    }
}
