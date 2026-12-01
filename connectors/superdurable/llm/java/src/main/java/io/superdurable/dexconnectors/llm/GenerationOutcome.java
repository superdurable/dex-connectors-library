// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.io.IOException;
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
        Result result = new Result(requestedModel, initialReceipt);
        boolean streamed = exchange.isEventStream(response);
        SafeDeltaWriter safe = new SafeDeltaWriter(credential, writer);
        try {
            ResponsesDecoder.Result decoded =
                    exchange.decodeSuccess(response, maximumBytes, maximumEventBytes, safe);
            safe.finish();
            return complete(exchange.protocol, request, decoded, credential, streamed, writer);
        } catch (ResponsesDecoder.ReportedException reported) {
            List<String> tokens = new ArrayList<>();
            for (String token : reported.errorTokens)
                if (token.matches("[A-Za-z0-9_.:-]{1,64}") && !reveals(token, credential))
                    tokens.add(token);
            String message =
                    "provider reported an error inside a 2xx response"
                            + (tokens.isEmpty() ? "" : " " + String.join(" ", tokens));
            ErrorOutcome outcome;
            switch (exchange.protocol) {
                case RESPONSES:
                    outcome = ResponsesDecoder.classifyError(null, tokens);
                    break;
                case GEMINI:
                    outcome = GeminiGenerateContent.classifyError(null, tokens);
                    break;
                case CLAUDE:
                case MESSAGES_GATEWAY:
                    outcome = MessagesDecoder.classifyError(null, tokens);
                    break;
                default:
                    outcome = exchange.protocol.chat.classifyError(null, tokens);
            }
            switch (outcome.disposition) {
                case BLOCKED:
                    result.reason = "contentPolicy";
                    return result.branch("blocked", "", result.failure(outcome.kind, message));
                case RETRY:
                    return QueryAttempt.retry(result.failure(outcome.kind, message));
                case PROVIDER_REJECTED:
                    return result.branch(
                            "providerRejected", "", result.failure(outcome.kind, message));
                default:
                    return result.invalid(message);
            }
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
