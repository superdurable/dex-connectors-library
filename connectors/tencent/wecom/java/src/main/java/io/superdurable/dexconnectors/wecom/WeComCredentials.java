// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.wecom;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.SecretString;

import java.util.*;

/** Private sender credentials for a named WeCom project connection. */
public final class WeComCredentials {
    final String method, corpId, agentId;
    final SecretString webhookKey, corpSecret;

    private WeComCredentials(
            String method,
            String corpId,
            String agentId,
            SecretString webhookKey,
            SecretString corpSecret) {
        this.method = method;
        this.corpId = corpId;
        this.agentId = agentId;
        this.webhookKey = webhookKey;
        this.corpSecret = corpSecret;
    }

    /** Bind the private key of one WeCom group robot. */
    public static WeComCredentials groupRobot(SecretString webhookKey) {
        return new WeComCredentials(
                "group-robot", "", "", Objects.requireNonNull(webhookKey), new SecretString(""));
    }

    /** Bind the identifiers and secret of a self-built WeCom application. */
    public static WeComCredentials application(String corpId, String agentId, SecretString secret) {
        return new WeComCredentials(
                "application",
                Objects.requireNonNull(corpId),
                Objects.requireNonNull(agentId),
                new SecretString(""),
                Objects.requireNonNull(secret));
    }

    boolean hasRequiredFields() {
        return "group-robot".equals(method)
                ? !webhookKey.reveal().isEmpty()
                : "application".equals(method)
                        && !corpId.isEmpty()
                        && !agentId.isEmpty()
                        && !corpSecret.reveal().isEmpty();
    }

    static WeComCredentials decode(ObjectNode fields) {
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> field = entries.next();
            if (!Arrays.asList("auth_method", "webhook_key", "corp_id", "agent_id", "corp_secret")
                            .contains(field.getKey())
                    || !(field.getValue().isTextual() || field.getValue().isNull()))
                throw new IllegalArgumentException("Invalid WeCom credential material");
        }
        String method = fields.path("auth_method").asText("");
        if (method.isEmpty() || "group-robot".equals(method))
            return groupRobot(new SecretString(required(fields, "webhook_key")));
        if ("application".equals(method))
            return application(
                    required(fields, "corp_id"),
                    required(fields, "agent_id"),
                    new SecretString(required(fields, "corp_secret")));
        throw new IllegalArgumentException("Invalid WeCom credential method");
    }

    private static String required(ObjectNode fields, String name) {
        String value = fields.path(name).asText("");
        if (value.isEmpty()) throw new IllegalArgumentException("Incomplete WeCom credential");
        return value;
    }
}
