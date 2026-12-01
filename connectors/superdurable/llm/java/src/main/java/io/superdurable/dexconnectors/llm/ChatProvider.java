// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome.Disposition;

import java.util.*;
import java.util.regex.Pattern;

/** Selects the documented Chat Completions settings for a provider and model. */
public enum ChatProvider {
    /** The openai-compatible Chat Completions dialect. */
    GATEWAY(2.0, ""),
    /** The deepseek Chat Completions dialect. */
    DEEPSEEK(null, "none low high max"),
    /** The meta Chat Completions dialect. */
    META(2.0, "minimal low medium high xhigh"),
    /** The mistral Chat Completions dialect. */
    MISTRAL(1.5, ""),
    /** The kimi Chat Completions dialect. */
    KIMI(null, ""),
    /** The xai Chat Completions dialect. */
    XAI(2.0, "low medium high xhigh"),
    /** The qwen Chat Completions dialect. */
    QWEN(1.9999999999999998, "");
    private final String efforts;
    final Double maximumTemperature;

    ChatProvider(Double maximumTemperature, String efforts) {
        this.maximumTemperature = maximumTemperature;
        this.efforts = efforts;
    }

    static final class Settings {
        final List<String> efforts;
        final String tokenField;

        Settings(String efforts, boolean completionTokenField) {
            this.efforts = Arrays.asList(efforts.split(" "));
            this.tokenField = completionTokenField ? "max_completion_tokens" : "max_tokens";
        }
    }

    private static final class ModelRule {
        final ChatProvider provider;
        final Pattern pattern;
        final String efforts;
        final boolean completionTokens;

        ModelRule(ChatProvider provider, String pattern, String efforts, boolean completionTokens) {
            this.provider = provider;
            this.pattern = Pattern.compile(pattern);
            this.efforts = efforts;
            this.completionTokens = completionTokens;
        }
    }

    private static final ModelRule[] RULES = {
        new ModelRule(META, "^muse-spark-1\\.3$", "minimal low medium high xhigh max", false),
        new ModelRule(
                MISTRAL,
                "^mistral-(small-(2603|latest)|medium-(3|3-5|latest))$",
                "none high",
                false),
        new ModelRule(KIMI, "^kimi-k3", "low high max", false),
        new ModelRule(XAI, "^grok-4\\.3(-latest)?$", "none low medium high xhigh", false),
        new ModelRule(XAI, "^(grok-4\\.5(-latest)?|grok-build-latest)$", "low medium high", false),
        new ModelRule(
                XAI,
                "^(grok-4\\.20(-.+)?|grok-build-0\\.1|grok-code-fast(-1(-0825)?)?)$",
                "",
                false),
        new ModelRule(QWEN, "^qwen3\\.8-(max|max-0902|flash)$", "none low medium xhigh", true),
        new ModelRule(QWEN, "^qwen3\\.8-27b$", "none low medium xhigh", false),
        new ModelRule(QWEN, "^qwen3\\.8-2\\.4t-a95b$", "low medium xhigh", false),
        new ModelRule(
                QWEN,
                "^qwen3\\.([5-9]-(plus|flash)(-[0-9]{4}-[0-9]{2}-[0-9]{2})?|[7-9]-max(-preview|-[0-9]{4}-[0-9]{2}-[0-9]{2})?)$",
                "",
                true),
    };

    Settings settings(String model) {
        boolean completion = this == META || this == KIMI || this == XAI;
        for (ModelRule rule : RULES)
            if (rule.provider == this && rule.pattern.matcher(model).lookingAt())
                return new Settings(rule.efforts, completion || rule.completionTokens);
        return new Settings(efforts, completion);
    }

    /** Classify an HTTP error, or an error within a successful response when status is null. */
    public ErrorOutcome classifyError(Integer status, Collection<String> tokens) {
        int code = status == null ? 0 : status;
        if (this == QWEN) {
            if (has(tokens, "data_inspection_failed", "DataInspectionFailed"))
                return new ErrorOutcome(Disposition.BLOCKED, FailureKind.PROVIDER_REJECTION);
            if (code == 400 && tokens.contains("Arrearage")
                    || code == 403 && tokens.contains("AllocationQuota.FreeTierOnly")
                    || code == 429
                            && has(
                                    tokens,
                                    "CommodityNotPurchased",
                                    "PrepaidBillOverdue",
                                    "PostpaidBillOverdue",
                                    "BudgetLimitExceeded"))
                return new ErrorOutcome(Disposition.PROVIDER_REJECTED, FailureKind.QUOTA_EXHAUSTED);
        }
        if (this == META) {
            if (code == 400 && tokens.contains("content_policy_violation"))
                return new ErrorOutcome(Disposition.BLOCKED, FailureKind.PROVIDER_REJECTION);
            if (code == 501) return ErrorOutcome.fromHttpStatus(code);
            if (has(
                    tokens,
                    "server_error",
                    "server_shutting_down",
                    "service_overloaded",
                    "backend_unavailable"))
                return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
            if (has(tokens, "rate_limit_error", "rate_limit_exceeded"))
                return new ErrorOutcome(Disposition.RETRY, FailureKind.RATE_LIMIT);
        }
        if (this == KIMI) {
            if (code == 501) return ErrorOutcome.fromHttpStatus(code);
            if (tokens.contains("content_filter"))
                return new ErrorOutcome(Disposition.BLOCKED, FailureKind.PROVIDER_REJECTION);
            if (tokens.contains("exceeded_current_quota_error"))
                return new ErrorOutcome(Disposition.PROVIDER_REJECTED, FailureKind.QUOTA_EXHAUSTED);
            if (tokens.contains("engine_overloaded_error"))
                return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
            if (tokens.contains("rate_limit_reached_error"))
                return new ErrorOutcome(Disposition.RETRY, FailureKind.RATE_LIMIT);
            if (has(tokens, "server_error", "unexpected_output", "server_unavailable"))
                return new ErrorOutcome(Disposition.RETRY, FailureKind.AVAILABILITY);
        }
        return status == null
                ? new ErrorOutcome(Disposition.INVALID_RESPONSE, FailureKind.PROTOCOL)
                : ErrorOutcome.fromHttpStatus(code);
    }

    private static boolean has(Collection<String> tokens, String... names) {
        return !Collections.disjoint(tokens, Arrays.asList(names));
    }

    String[] errorPaths() {
        switch (this) {
            case XAI:
                return new String[] {"/code"};
            case MISTRAL:
                return new String[] {"/type", "/code"};
            default:
                return new String[] {"/error/type", "/error/code"};
        }
    }
}
