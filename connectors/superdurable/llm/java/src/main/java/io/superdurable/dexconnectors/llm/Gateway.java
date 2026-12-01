// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import java.net.URI;
import java.net.URISyntaxException;
import java.time.Duration;
import java.util.*;

/** Validated connection to an OpenAI-compatible or Anthropic-compatible API root. */
public final class Gateway {
    private final GenerationExchange.Protocol protocol;
    private final String baseUrl, model;
    private final AddressPolicy addressPolicy;

    private Gateway(
            GenerationExchange.Protocol protocol,
            String baseUrl,
            String model,
            AddressPolicy addressPolicy) {
        this.protocol = protocol;
        this.baseUrl = baseUrl;
        this.model = model;
        this.addressPolicy = addressPolicy;
    }

    /**
     * Validate the gateway and model picker without making network calls. OpenAI defaults to Chat
     * Completions.
     */
    public static Gateway resolve(
            String provider,
            String baseUrl,
            String model,
            String api,
            List<String> models,
            List<String> windows) {
        boolean chat = api == null || api.isEmpty() || api.equals("chat-completions");
        GenerationExchange.Protocol protocol;
        if ("openai-compatible".equals(provider) && chat)
            protocol = GenerationExchange.Protocol.CHAT_GATEWAY;
        else if ("openai-compatible".equals(provider) && "responses".equals(api))
            protocol = GenerationExchange.Protocol.RESPONSES;
        else if ("anthropic-compatible".equals(provider) && chat)
            protocol = GenerationExchange.Protocol.MESSAGES_GATEWAY;
        else throw new IllegalArgumentException("unsupported gateway provider or protocol");
        String selected = ModelIdRule.BODY.resolve(model, "");
        NamedProvider.validateModelList(
                ModelIdRule.BODY,
                selected,
                models == null ? Collections.emptyList() : models,
                windows == null ? Collections.emptyList() : windows);
        String base =
                ProviderHttp.validateBaseUrl(
                        baseUrl == null ? "" : baseUrl.replaceAll("(?U)^\\s+|\\s+$", ""));
        URI parsed;
        try {
            parsed = new URI(base);
        } catch (URISyntaxException invalid) {
            throw new IllegalArgumentException("invalid gateway base URL");
        }
        String host = parsed.getHost();
        if (host == null) throw new IllegalArgumentException("invalid gateway base URL");
        if (host.startsWith("[") && host.endsWith("]")) host = host.substring(1, host.length() - 1);
        String path = parsed.getRawPath();
        if (protocol == GenerationExchange.Protocol.MESSAGES_GATEWAY) {
            if (path.endsWith("/messages") || path.endsWith("/v1"))
                throw new IllegalArgumentException(
                        "Messages gateway root must precede /v1/messages");
        } else if (!path.endsWith("/v1"))
            throw new IllegalArgumentException("OpenAI gateway root must end in /v1");
        boolean loopback =
                "localhost".equalsIgnoreCase(host) || IpAddressLiterals.isLoopbackLiteral(host);
        AddressPolicy policy = loopback ? AddressPolicy.LOOPBACK_ONLY : AddressPolicy.PUBLIC_HTTPS;
        if (IpAddressLiterals.isLiteral(host)
                && !ProviderHttp.addressRefusalReason(host, parsed.getScheme(), policy).isEmpty())
            throw new IllegalArgumentException("gateway host must be public or loopback");
        return new Gateway(protocol, base, selected, policy);
    }

    /** Create a redirect-free transport that checks each resolved address before dialing. */
    public ProviderHttpClient httpClient() {
        return new ProviderHttpClient(Duration.ofSeconds(870), addressPolicy);
    }

    /** Encode one portable request using the configured model as the fallback. */
    public GenerationExchange prepare(TextGenerationRequest input) {
        return GenerationExchange.prepare(protocol, baseUrl, model, "", input);
    }
}
