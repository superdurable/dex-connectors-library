// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.io.IOException;
import java.time.*;
import java.util.*;

/** Converts a decoded generateText response into a typed Dex Query branch or retry. */
public final class GenerationOutcome {
    private final String requestedModel;
    private final Receipt initialReceipt;

    /** Start with the resolved model and a receipt naming the effective provider. */
    public GenerationOutcome(String requestedModel, Receipt receipt) {
        this.requestedModel = Objects.requireNonNull(requestedModel);
        initialReceipt = Objects.requireNonNull(receipt);
    }

    /**
     * Preserve validated metadata and counts on later failures. Only a non-streaming text branch
     * delivers its final text to the writer. Writer failure requests a Dex retry.
     */
    public QueryAttempt<TextGenerationResponse> complete(
            GenerationExchange.Protocol protocol,
            TextGenerationRequest request,
            ResponsesDecoder.Result decoded,
            String credential,
            boolean wasStreamed,
            ResponsesDecoder.DeltaWriter writer) {
        Result result = new Result(requestedModel, initialReceipt);
        if (!safeId(decoded.servedModel, credential) || !safeId(decoded.responseId, credential))
            return result.invalid("provider returned an invalid model or response identifier");
        result.servedModel = decoded.servedModel;
        result.responseId = decoded.responseId;
        result.receipt = result.receipt.toBuilder().providerObjectId(decoded.responseId).build();
        try {
            result.usage = decoded.usage.complete();
        } catch (ArithmeticException overflow) {
            return result.invalid("provider token usage exceeds the supported range");
        } catch (IllegalArgumentException negative) {
            return result.invalid("provider reported negative token usage");
        }
        if (reveals(decoded.providerFinishReason, credential))
            return result.invalid("provider returned an invalid finish reason");
        if (decoded.providerFinishReason.matches("[A-Za-z0-9_.:-]{1,64}"))
            result.providerReason = decoded.providerFinishReason;
        String reason =
                decoded.isRefusal ? "refusal" : finishReason(protocol, result.providerReason);
        if (reason.isEmpty())
            return result.invalid(
                    result.providerReason.isEmpty()
                            ? "provider returned no recognizable finish reason"
                            : "provider stopped for an unsupported reason: "
                                    + result.providerReason);
        result.reason = reason;
        String text = decoded.text;
        Failure failure = null;
        String branch = "generated";
        switch (reason) {
            case "refusal":
                return result.branch(
                        "blocked",
                        "",
                        result.failure(
                                FailureKind.PROVIDER_REJECTION, "the model refused the request"));
            case "contentPolicy":
                return result.branch(
                        "blocked",
                        "",
                        result.failure(
                                FailureKind.PROVIDER_REJECTION,
                                "provider stopped the response for a content policy"));
            case "length":
                branch = "truncated";
                failure =
                        result.failure(
                                FailureKind.RESPONSE_TOO_LARGE,
                                "provider stopped at the output token limit");
                break;
            default:
                if (text.isEmpty()) return result.invalid("provider finished without text");
                try {
                    text = request.extractStructuredAnswer(text);
                } catch (IllegalArgumentException invalid) {
                    return result.invalid(
                            "structured output does not match its schema " + invalid.getMessage());
                }
        }
        if (reveals(text, credential))
            return result.invalid("provider returned credential-bearing text");
        if (!wasStreamed && !text.isEmpty())
            try {
                writer.write(text);
            } catch (IOException unavailable) {
                return QueryAttempt.retry(
                        result.failure(
                                FailureKind.AVAILABILITY, "the text stream could not be written"));
            }
        return result.branch(branch, text, failure);
    }

    /** Dispatch one prepared request, returning its typed outcome or a safe transport retry. */
    public QueryAttempt<TextGenerationResponse> execute(
            GenerationExchange exchange,
            ProviderHttpTransport transport,
            TextGenerationRequest request,
            String credential,
            long maximumBytes,
            int maximumEventBytes,
            ResponsesDecoder.DeltaWriter writer) {
        Result result = new Result(requestedModel, initialReceipt);
        if (!ProviderHttp.isHeaderSafeCredential(credential))
            return result.branch(
                    "defect",
                    "",
                    result.failure(
                            FailureKind.AUTHENTICATION, "connection credentials are invalid"));
        ProviderHttpResponse response;
        try {
            response = exchange.send(transport, credential);
        } catch (IOException unavailable) {
            return QueryAttempt.retry(
                    result.failure(
                            FailureKind.TRANSPORT,
                            "provider request failed before a response was received"));
        }
        return readResponse(
                exchange, response, request, credential, maximumBytes, maximumEventBytes, writer);
    }

    /**
     * Consume a provider HTTP response, applying its error rules and retry hints before decoding
     * successes.
     */
    public QueryAttempt<TextGenerationResponse> readResponse(
            GenerationExchange exchange,
            ProviderHttpResponse response,
            TextGenerationRequest request,
            String credential,
            long maximumBytes,
            int maximumEventBytes,
            ResponsesDecoder.DeltaWriter writer) {
        int status = response.getStatusCode();
        if (status >= 200 && status < 300)
            return readSuccess(
                    exchange,
                    response,
                    request,
                    credential,
                    maximumBytes,
                    maximumEventBytes,
                    writer);
        String retryAfter = response.getHeaders().first("Retry-After");
        byte[] body;
        try {
            body = response.readPrefix(ProviderHttp.MAX_ERROR_BODY_BYTES);
        } catch (ProviderTransportException unreadable) {
            // Status still classifies an unreadable error body.
            body = new byte[0];
        }
        List<String> tokens;
        Duration delay = Duration.ZERO;
        switch (exchange.protocol) {
            case GEMINI:
                tokens = GeminiGenerateContent.errorTokens(body);
                delay = GeminiGenerateContent.retryDelay(body);
                break;
            case RESPONSES:
                tokens =
                        ProviderHttp.readErrorTokens(
                                body, Arrays.asList("/error/type", "/error/code"));
                break;
            case CLAUDE:
            case MESSAGES_GATEWAY:
                tokens =
                        ProviderHttp.readErrorTokens(
                                body, Arrays.asList("/error/type", "/error/details/error_code"));
                break;
            default:
                tokens =
                        ProviderHttp.readErrorTokens(
                                body, Arrays.asList(exchange.protocol.chat.errorPaths()));
        }
        if (delay.isZero()) delay = ProviderHttp.parseRetryAfter(retryAfter, Instant.now());
        return providerError(
                new Result(
                        requestedModel,
                        receiptFromHeaders(exchange.protocol, response.getHeaders(), credential)),
                exchange.protocol,
                status,
                tokens,
                credential,
                delay);
    }

    private Receipt receiptFromHeaders(
            GenerationExchange.Protocol protocol, ProviderHttpHeaders headers, String credential) {
        Receipt.Builder receipt = initialReceipt.toBuilder();
        for (String name : requestIdHeaders(protocol)) {
            String raw = headers.first(name);
            String value = raw == null ? "" : trimHeader(raw);
            if (!value.isEmpty() && safeId(value, credential)) {
                receipt.providerRequestId(value);
                break;
            }
        }
        for (String name : rateLimitHeaders(protocol)) {
            String raw = headers.first(name);
            if (raw == null) continue;
            String value = trimHeader(raw);
            if (value.matches("[ -~]{1,256}") && !reveals(value, credential))
                receipt.putMetadata(name, value);
        }
        return receipt.build();
    }

    private static String trimHeader(String value) {
        return value.replaceAll("(?U)^\\s+|\\s+$", "");
    }

    private static List<String> requestIdHeaders(GenerationExchange.Protocol protocol) {
        switch (protocol) {
            case CLAUDE:
            case MESSAGES_GATEWAY:
                return Arrays.asList("request-id");
            case GEMINI:
                return Arrays.asList("x-goog-request-id", "x-request-id");
            case DEEPSEEK:
                return Arrays.asList("x-ds-trace-id");
            case MISTRAL:
                return Arrays.asList("mistral-correlation-id");
            default:
                return Collections.singletonList("x-request-id");
        }
    }

    private static List<String> rateLimitHeaders(GenerationExchange.Protocol protocol) {
        switch (protocol) {
            case RESPONSES:
                return Arrays.asList(
                        "x-ratelimit-limit-requests",
                        "x-ratelimit-remaining-requests",
                        "x-ratelimit-limit-tokens",
                        "x-ratelimit-remaining-tokens",
                        "x-ratelimit-reset-requests",
                        "x-ratelimit-reset-tokens");
            case META:
                return Arrays.asList(
                        "x-ratelimit-limit-requests",
                        "x-ratelimit-remaining-requests",
                        "x-ratelimit-limit-tokens",
                        "x-ratelimit-remaining-tokens");
            case CLAUDE:
            case MESSAGES_GATEWAY:
                return Arrays.asList(
                        "anthropic-ratelimit-requests-limit",
                        "anthropic-ratelimit-requests-remaining",
                        "anthropic-ratelimit-tokens-limit",
                        "anthropic-ratelimit-tokens-remaining",
                        "anthropic-ratelimit-input-tokens-limit",
                        "anthropic-ratelimit-input-tokens-remaining",
                        "anthropic-ratelimit-output-tokens-limit",
                        "anthropic-ratelimit-output-tokens-remaining");
            case MISTRAL:
                return Arrays.asList("x-ratelimit-remaining");
            default:
                return Collections.emptyList();
        }
    }

    private static QueryAttempt<TextGenerationResponse> providerError(
            Result result,
            GenerationExchange.Protocol protocol,
            Integer status,
            List<String> errorTokens,
            String credential,
            Duration delay) {
        List<String> tokens = new ArrayList<>();
        for (String token : errorTokens)
            if (token.matches("[A-Za-z0-9_.:-]{1,64}") && !reveals(token, credential))
                tokens.add(token);
        String message =
                (status == null
                                ? "provider reported an error inside a 2xx response"
                                : "provider returned HTTP " + status)
                        + (tokens.isEmpty() ? "" : " " + String.join(" ", tokens));
        ErrorOutcome outcome;
        switch (protocol) {
            case RESPONSES:
                outcome = ResponsesDecoder.classifyError(status, tokens);
                break;
            case GEMINI:
                outcome = GeminiGenerateContent.classifyError(status, tokens);
                break;
            case CLAUDE:
            case MESSAGES_GATEWAY:
                outcome = MessagesDecoder.classifyError(status, tokens);
                break;
            default:
                outcome = protocol.chat.classifyError(status, tokens);
        }
        switch (outcome.disposition) {
            case BLOCKED:
                result.reason = "contentPolicy";
                return result.branch("blocked", "", result.failure(outcome.kind, message));
            case RETRY:
                return QueryAttempt.retry(result.failure(outcome.kind, message), delay);
            case PROVIDER_REJECTED:
                return result.branch("providerRejected", "", result.failure(outcome.kind, message));
            default:
                return result.invalid(message);
        }
    }

    /**
     * Consume a successful HTTP response, forwarding credential-safe text and returning a Dex Query
     * attempt.
     */
    public QueryAttempt<TextGenerationResponse> readSuccess(
            GenerationExchange exchange,
            ProviderHttpResponse response,
            TextGenerationRequest request,
            String credential,
            long maximumBytes,
            int maximumEventBytes,
            ResponsesDecoder.DeltaWriter writer) {
        GenerationOutcome observed =
                new GenerationOutcome(
                        requestedModel,
                        receiptFromHeaders(exchange.protocol, response.getHeaders(), credential));
        Result result = new Result(requestedModel, observed.initialReceipt);
        boolean streamed = exchange.isEventStream(response);
        SafeDeltaWriter safe = new SafeDeltaWriter(credential, writer);
        try {
            ResponsesDecoder.Result decoded =
                    exchange.decodeSuccess(response, maximumBytes, maximumEventBytes, safe);
            safe.finish();
            return observed.complete(
                    exchange.protocol, request, decoded, credential, streamed, writer);
        } catch (ResponsesDecoder.ReportedException reported) {
            return providerError(
                    result,
                    exchange.protocol,
                    null,
                    reported.errorTokens,
                    credential,
                    Duration.ZERO);
        } catch (BodyTooLargeException | ServerSentEventReader.SizeLimitException oversized) {
            return result.branch(
                    "invalidResponse",
                    "",
                    result.failure(
                            FailureKind.RESPONSE_TOO_LARGE,
                            "provider response exceeds the configured size limit"));
        } catch (DeltaWriteException unavailable) {
            return QueryAttempt.retry(
                    result.failure(
                            FailureKind.AVAILABILITY, "the text stream could not be written"));
        } catch (ProviderJson.InvalidPayload malformed) {
            return result.invalid("provider response does not match its documented format");
        } catch (IOException interrupted) {
            return QueryAttempt.retry(
                    result.failure(
                            FailureKind.TRANSPORT,
                            "provider response ended before it was complete"));
        }
    }

    private static final class DeltaWriteException extends IOException {
        private static final long serialVersionUID = 1L;
    }

    private static final class SafeDeltaWriter implements ResponsesDecoder.DeltaWriter {
        final String credential;
        final ResponsesDecoder.DeltaWriter writer;
        String pending = "";

        SafeDeltaWriter(String credential, ResponsesDecoder.DeltaWriter writer) {
            this.credential = credential;
            this.writer = writer;
        }

        public void write(String part) throws IOException {
            String combined = pending + part;
            if (reveals(combined, credential)) throw ProviderJson.invalid();
            int safeEnd = combined.length();
            for (int i = Math.max(0, combined.length() - credential.length() + 1);
                    i < combined.length();
                    i++) {
                if (credential.regionMatches(0, combined, i, combined.length() - i)) {
                    safeEnd = i;
                    break;
                }
            }
            pending = combined.substring(safeEnd);
            deliver(combined.substring(0, safeEnd));
        }

        void finish() throws DeltaWriteException {
            deliver(pending);
        }

        void deliver(String text) throws DeltaWriteException {
            if (text.isEmpty()) return;
            try {
                writer.write(text);
            } catch (IOException error) {
                throw new DeltaWriteException();
            }
        }
    }

    private static boolean reveals(String value, String credential) {
        return !credential.isEmpty() && value.contains(credential);
    }

    private static boolean safeId(String id, String credential) {
        return id.isEmpty()
                || id.length() <= 256
                        && io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp
                                .isHeaderSafeCredential(id)
                        && !reveals(id, credential);
    }

    private static String finishReason(GenerationExchange.Protocol protocol, String token) {
        switch (protocol) {
            case GEMINI:
                return GeminiGenerateContent.finishReason(token).orElse("");
            case RESPONSES:
                switch (token) {
                    case "completed":
                        return "stop";
                    case "max_output_tokens":
                        return "length";
                    case "content_filter":
                        return "contentPolicy";
                    default:
                        return "";
                }
            case CLAUDE:
            case MESSAGES_GATEWAY:
                switch (token) {
                    case "end_turn":
                    case "stop_sequence":
                        return "stop";
                    case "max_tokens":
                    case "model_context_window_exceeded":
                        return "length";
                    case "refusal":
                        return "refusal";
                    default:
                        return "";
                }
            default:
                if (protocol == GenerationExchange.Protocol.MISTRAL && token.equals("model_length"))
                    return "length";
                if (protocol == GenerationExchange.Protocol.XAI && token.equals("end_turn"))
                    return "stop";
                switch (token) {
                    case "stop":
                        return "stop";
                    case "length":
                        return "length";
                    case "content_filter":
                        return "contentPolicy";
                    default:
                        return "";
                }
        }
    }

    QueryAttempt<TextGenerationResponse> defect(FailureKind kind, String message) {
        Result result = new Result(requestedModel, initialReceipt);
        return result.branch("defect", "", result.failure(kind, message));
    }

    private static final class Result {
        final String requestedModel;
        Receipt receipt;
        String servedModel = "", responseId = "", reason = "", providerReason = "";
        Usage usage;

        Result(String requestedModel, Receipt receipt) {
            this.requestedModel = requestedModel;
            this.receipt = receipt;
        }

        Failure failure(FailureKind kind, String message) {
            return new Failure(kind, receipt.getProvider(), "generateText", message);
        }

        QueryAttempt<TextGenerationResponse> invalid(String message) {
            return branch("invalidResponse", "", failure(FailureKind.PROTOCOL, message));
        }

        QueryAttempt<TextGenerationResponse> branch(String branch, String text, Failure failure) {
            return QueryAttempt.branch(
                    branch,
                    new TextGenerationResponse(
                            text,
                            requestedModel,
                            servedModel,
                            responseId,
                            reason,
                            providerReason,
                            usage),
                    receipt,
                    failure);
        }
    }
}
