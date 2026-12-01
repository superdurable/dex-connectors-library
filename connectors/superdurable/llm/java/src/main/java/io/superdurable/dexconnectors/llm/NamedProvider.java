// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.textgen.ModelIdRule;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import java.time.Duration;
import java.util.*;

/** Regional endpoints and generation defaults for named providers. Holds no credentials. */
public final class NamedProvider {
    /** Protocol used for generation. */
    public final GenerationExchange.Protocol protocol;

    /** Fixed provider endpoint for the selected region. */
    public final String baseUrl;

    /** Canonical connection model. */
    public final String model;

    /** Maximum duration of one provider exchange. */
    public final Duration requestTimeout;

    /** Maximum bytes consumed from one generation response. */
    public final long maxResponseBytes;

    private NamedProvider(
            GenerationExchange.Protocol protocol,
            String baseUrl,
            String model,
            long maxResponseBytes) {
        this.protocol = protocol;
        this.baseUrl = baseUrl;
        this.model = model;
        boolean deepSeek = protocol == GenerationExchange.Protocol.DEEPSEEK;
        this.requestTimeout = Duration.ofSeconds(deepSeek ? 1170 : 870);
        this.maxResponseBytes =
                maxResponseBytes == 0 ? (deepSeek ? 64 : 8) * (1L << 20) : maxResponseBytes;
    }

    /**
     * Resolve the named provider, region and model. Empty region selects global and zero bytes
     * selects its default limit.
     */
    public static NamedProvider resolve(
            String provider, String region, String model, long maxResponseBytes) {
        return resolve(
                provider,
                region,
                model,
                maxResponseBytes,
                Collections.emptyList(),
                Collections.emptyList());
    }

    /**
     * Resolve a named provider and validate optional picker model IDs and token windows. A Step may
     * still override the model.
     */
    public static NamedProvider resolve(
            String provider,
            String region,
            String model,
            long maxResponseBytes,
            List<String> models,
            List<String> modelContextWindowTokens) {
        if (maxResponseBytes < 0)
            throw new IllegalArgumentException("invalid maximum response size");
        GenerationExchange.Protocol protocol;
        String defaultModel;
        switch (provider == null ? "" : provider) {
            case "openai":
                protocol = GenerationExchange.Protocol.RESPONSES;
                defaultModel = "gpt-6-sol";
                break;
            case "anthropic":
                protocol = GenerationExchange.Protocol.CLAUDE;
                defaultModel = "claude-sonnet-5";
                break;
            case "gemini":
                protocol = GenerationExchange.Protocol.GEMINI;
                defaultModel = "gemini-3.5-flash-lite";
                break;
            case "qwen":
                protocol = GenerationExchange.Protocol.QWEN;
                defaultModel = "qwen3.7-plus";
                break;
            case "deepseek":
                protocol = GenerationExchange.Protocol.DEEPSEEK;
                defaultModel = "deepseek-flash";
                break;
            case "meta":
                protocol = GenerationExchange.Protocol.META;
                defaultModel = "muse-spark-1.3";
                break;
            case "mistral":
                protocol = GenerationExchange.Protocol.MISTRAL;
                defaultModel = "mistral-large-2512";
                break;
            case "kimi":
                protocol = GenerationExchange.Protocol.KIMI;
                defaultModel = "kimi-k2.6";
                break;
            case "xai":
                protocol = GenerationExchange.Protocol.XAI;
                defaultModel = "grok-4.3";
                break;
            default:
                throw new IllegalArgumentException("unknown named LLM provider");
        }
        ModelIdRule modelRule =
                protocol == GenerationExchange.Protocol.GEMINI
                        ? ModelIdRule.PATH_SEGMENT
                        : ModelIdRule.BODY;
        String connectionModel = modelRule.resolve(model, defaultModel);
        validateModelList(
                modelRule,
                connectionModel,
                models == null ? Collections.emptyList() : models,
                modelContextWindowTokens == null
                        ? Collections.emptyList()
                        : modelContextWindowTokens);
        return new NamedProvider(
                protocol, endpoint(provider, region), connectionModel, maxResponseBytes);
    }

    static void validateModelList(
            ModelIdRule rule, String connectionModel, List<String> models, List<String> windows) {
        if (models.size() > 100)
            throw new IllegalArgumentException("configuration models holds more than 100 entries");
        Set<String> listed = new HashSet<>();
        for (int i = 0; i < models.size(); i++) {
            String field = "configuration models entry " + (i + 1);
            String model = listedModel(rule, models.get(i), field);
            if (!listed.add(model))
                throw new IllegalArgumentException(field + " repeats an earlier entry");
        }
        if (!listed.isEmpty() && !listed.contains(connectionModel))
            throw new IllegalArgumentException(
                    "configuration model must be one of the models entries");
        Set<String> configured = new HashSet<>();
        for (int i = 0; i < windows.size(); i++) {
            String field = "configuration modelContextWindowTokens entry " + (i + 1);
            String entry = windows.get(i);
            int separator = entry == null ? -1 : entry.lastIndexOf('=');
            if (separator < 0)
                throw new IllegalArgumentException(
                        field + " must be written as <model ID>=<tokens>");
            String model = listedModel(rule, entry.substring(0, separator), field);
            String tokens = entry.substring(separator + 1).replaceAll("(?U)^\\s+|\\s+$", "");
            if (!tokens.matches("[0-9]{1,9}")
                    || Integer.parseInt(tokens) < 1
                    || Integer.parseInt(tokens) > 100000000)
                throw new IllegalArgumentException(
                        field + " tokens must be a whole number from 1 to 100000000");
            if (!listed.contains(model))
                throw new IllegalArgumentException(
                        field + " names a model that models does not list");
            if (!configured.add(model))
                throw new IllegalArgumentException(field + " repeats an earlier model");
        }
    }

    private static String listedModel(ModelIdRule rule, String model, String field) {
        try {
            return rule.resolve(model, "");
        } catch (IllegalArgumentException invalid) {
            throw new IllegalArgumentException(field + ": " + invalid.getMessage());
        }
    }

    private static String endpoint(String provider, String region) {
        switch (provider + "/" + (region == null || region.isEmpty() ? "global" : region)) {
            case "openai/global":
                return "https://api.openai.com/v1";
            case "anthropic/global":
                return "https://api.anthropic.com";
            case "gemini/global":
                return "https://generativelanguage.googleapis.com/v1beta";
            case "qwen/global":
                return "https://dashscope-intl.aliyuncs.com/compatible-mode/v1";
            case "qwen/hong-kong":
                return "https://cn-hongkong.dashscope.aliyuncs.com/compatible-mode/v1";
            case "qwen/china":
                return "https://dashscope.aliyuncs.com/compatible-mode/v1";
            case "deepseek/global":
                return "https://api.deepseek.com";
            case "meta/global":
                return "https://api.meta.ai";
            case "mistral/global":
                return "https://api.mistral.ai/v1";
            case "mistral/eu":
                return "https://api.eu.mistral.ai/v1";
            case "mistral/us":
                return "https://api.us.mistral.ai/v1";
            case "kimi/global":
                return "https://api.moonshot.ai/v1";
            case "kimi/china":
                return "https://api.moonshot.cn/v1";
            case "xai/global":
                return "https://api.x.ai/v1";
            case "xai/us":
                return "https://us.api.x.ai/v1";
            default:
                throw new IllegalArgumentException("provider does not serve the configured region");
        }
    }

    /** Prepare a generation request. A request model overrides the connection model. */
    public GenerationExchange prepare(String workspaceId, TextGenerationRequest input) {
        return GenerationExchange.prepare(protocol, baseUrl, model, workspaceId, input);
    }
}
