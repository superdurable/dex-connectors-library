// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webhook;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.sdk.trigger.*;
import io.superdurable.dexconnectors.sdk.webhooktrigger.*;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.ZoneOffset;
import java.util.*;
import java.util.regex.Pattern;

/** Decodes verified requests and resolves the stable provider ID used by Dex Trigger targets. */
public final class RequestEventDecoder implements WebhookEventDecoder<WebhookRequestEvent> {
    private static final String TOKEN = "[!#$%&'*+.^_`|~0-9a-zA-Z-]+";
    private static final Pattern MEDIA =
            Pattern.compile(
                    "\\s*("
                            + TOKEN
                            + "/"
                            + TOKEN
                            + ")(?:\\s*;\\s*"
                            + TOKEN
                            + "=(?:"
                            + TOKEN
                            + "|\"(?:[^\"\\\\\\r\\n]|\\\\.)*\"))*\\s*;?\\s*");
    private final boolean standard;
    private final String idHeader;
    private final JsonPointer idPointer;
    private final Set<String> forwarded = new LinkedHashSet<>();

    /** Validate connection settings before creating the shared endpoint. */
    public RequestEventDecoder(JsonNode config) {
        if (config == null || !config.isObject())
            throw new IllegalArgumentException("Expected webhook settings");
        WebhookClient.validateConfig(config);
        standard = "standardWebhooks".equals(config.path("verification").asText());
        idHeader = config.path("eventIdHeader").asText("").trim();
        idPointer = JsonPointer.compile(config.path("eventIdPointer").asText(""));
        for (JsonNode name : config.path("forwardedHeaders")) {
            char[] chars = name.asText().trim().toLowerCase(Locale.ROOT).toCharArray();
            for (int i = 0; i < chars.length; i++)
                if (i == 0 || chars[i - 1] == '-') chars[i] = Character.toUpperCase(chars[i]);
            forwarded.add(new String(chars));
        }
    }

    @Override
    public TriggerEvent<WebhookRequestEvent> decodeEvent(WebhookRequest request) throws Exception {
        String content = request.header("content-type");
        java.util.regex.Matcher media = MEDIA.matcher(content == null ? "" : content);
        if (!media.matches()) throw new IllegalArgumentException("Invalid webhook content type");
        String type = media.group(1).toLowerCase(Locale.ROOT);
        byte[] bytes = request.getBody();
        String text = new String(bytes, StandardCharsets.UTF_8);
        String json = null;
        Map<String, List<String>> form = new LinkedHashMap<>();
        if ("application/json".equals(type)) {
            try (JsonParser parser = WebhookClient.JSON.getFactory().createParser(text)) {
                if (parser.nextToken() == null)
                    throw new IllegalArgumentException("Missing webhook JSON");
                parser.skipChildren();
                if (parser.nextToken() != null)
                    throw new IllegalArgumentException("Trailing webhook JSON");
            } catch (java.io.IOException invalid) {
                throw new IllegalArgumentException("Invalid webhook JSON");
            }
            json = text;
        } else if ("application/x-www-form-urlencoded".equals(type)) {
            if (text.indexOf(';') >= 0) throw new IllegalArgumentException("Invalid webhook form");
            for (String part : text.split("&", -1)) {
                if (part.isEmpty()) continue;
                String[] pair = part.split("=", 2);
                try {
                    String name = URLDecoder.decode(pair[0], "UTF-8");
                    String value = pair.length == 1 ? "" : URLDecoder.decode(pair[1], "UTF-8");
                    form.computeIfAbsent(name, ignored -> new ArrayList<>()).add(value);
                } catch (IllegalArgumentException invalid) {
                    throw new IllegalArgumentException("Invalid webhook form encoding");
                }
            }
        } else throw new IllegalArgumentException("Unsupported webhook content type");
        Map<String, String> headers = new LinkedHashMap<>();
        for (String name : forwarded) {
            List<String> values = request.headerValues(name);
            if (!values.isEmpty()) headers.put(name, String.join(", ", values));
        }
        WebhookRequestEvent payload =
                new WebhookRequestEvent(
                        type, headers, json, form, request.getReceivedAt().toString());
        String id = standard ? request.header("webhook-id") : request.header(idHeader);
        if (!standard && (id == null || id.isEmpty())) {
            if (!idPointer.matches()) id = payload.scalar(idPointer);
            else {
                StringBuilder digest = new StringBuilder(64);
                for (byte b : MessageDigest.getInstance("SHA-256").digest(bytes))
                    digest.append(String.format(Locale.ROOT, "%02x", b));
                id = digest.toString();
            }
        }
        if (id == null || !id.matches("[!-~]{1,256}"))
            throw new IllegalArgumentException("Invalid webhook event ID");
        return new TriggerEvent<>(id, request.getReceivedAt().atOffset(ZoneOffset.UTC), payload);
    }

    /** Build one binding's deterministic body filter. Empty settings accept every delivery. */
    public static TriggerFilter<WebhookRequestEvent> bindingFilter(
            String pointer, List<String> values) {
        if ((pointer == null || pointer.isEmpty()) && (values == null || values.isEmpty()))
            return event -> true;
        if (pointer == null
                || !pointer.startsWith("/")
                || Pattern.compile("~(?![01])").matcher(pointer).find()
                || values == null
                || values.isEmpty()
                || values.contains(null))
            throw new IllegalArgumentException("Invalid webhook binding filter");
        JsonPointer path = JsonPointer.compile(pointer);
        Set<String> accepted = new HashSet<>(values);
        return event -> accepted.contains(event.getPayload().scalar(path));
    }
}
