// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.textgen.ModelIdRule;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import java.time.Duration;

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
        return new NamedProvider(
                protocol,
                endpoint(provider, region),
                modelRule.resolve(model, defaultModel),
                maxResponseBytes);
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
