// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/** Private credentials for GitHub OAuth access. */
public final class GitHubCredentials {
    private static final Set<String> FIELDS = Collections.unmodifiableSet(new HashSet<>(Arrays.asList(
            "access_token", "refresh_token", "oauth_client_id", "oauth_client_secret")));
    static final CredentialFieldAccessor<GitHubCredentials> ACCESSOR = new Accessor();

    final String authMethod;
    final SecretString accessToken;
    private final SecretString refreshToken;
    private final String clientId;
    private final SecretString clientSecret;

    /**
     * Construct private material for a GitHub connection.
     *
     * @param authMethod manifest authorization method
     * @param accessToken current access token, which may be empty before refresh
     * @param refreshToken rotating refresh token when available
     * @param clientId the GitHub OAuth application client ID
     * @param clientSecret the GitHub OAuth application secret
     */
    public GitHubCredentials(String authMethod, SecretString accessToken, SecretString refreshToken,
            String clientId, SecretString clientSecret) {
        this.authMethod = Objects.requireNonNull(authMethod);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
    }

    static GitHubCredentials fromMaterial(ObjectNode material, String fallbackMethod) {
        Iterator<String> names = material.fieldNames();
        while (names.hasNext()) {
            String name = names.next();
            if (!FIELDS.contains(name) && !"auth_method".equals(name))
                throw new IllegalArgumentException("Unexpected GitHub credential field");
        }
        String method = text(material, "auth_method");
        if (!method.isEmpty() && !fallbackMethod.isEmpty() && !method.equals(fallbackMethod))
            throw new IllegalArgumentException("Stored GitHub authorization method differs from the connection");
        method = method.isEmpty() ? fallbackMethod : method;
        if (!GitHubClient.isMethod(method))
            throw new IllegalArgumentException("Unknown GitHub authorization method");
        return new GitHubCredentials(method,
                new SecretString(text(material, "access_token")), new SecretString(text(material, "refresh_token")),
                text(material, "oauth_client_id"), new SecretString(text(material, "oauth_client_secret")));
    }

    ObjectNode toMaterial() {
        ObjectNode material = GitHubClient.JSON.createObjectNode().put("auth_method", authMethod);
        for (String name : FIELDS) material.put(name, ACCESSOR.readCredentialField(this, name));
        return material;
    }

    boolean reflects(String value) {
        if (!clientId.isEmpty() && value.contains(clientId)) return true;
        for (SecretString key : Arrays.asList(accessToken, refreshToken, clientSecret)) {
            String secret = key.reveal();
            if (!secret.isEmpty() && value.contains(secret)) return true;
        }
        return false;
    }

    private static String text(ObjectNode material, String name) {
        JsonNode value = material.path(name);
        if (value.isMissingNode() || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Invalid GitHub credential field");
        return value.textValue();
    }

    private static final class Accessor implements CredentialFieldAccessor<GitHubCredentials> {
        @Override public Set<String> getCredentialFieldNames() {
            return FIELDS;
        }

        @Override public String readCredentialField(GitHubCredentials credentials, String name) {
            switch (name) {
                case "access_token": return credentials.accessToken.reveal();
                case "refresh_token": return credentials.refreshToken.reveal();
                case "oauth_client_id": return credentials.clientId;
                case "oauth_client_secret": return credentials.clientSecret.reveal();
                default: throw new IllegalArgumentException("Unknown GitHub credential field");
            }
        }

        @Override public GitHubCredentials withCredentialFields(GitHubCredentials current, Map<String, String> fields) {
            return new GitHubCredentials(current.authMethod,
                    new SecretString(fields.getOrDefault("access_token", current.accessToken.reveal())),
                    new SecretString(fields.getOrDefault("refresh_token", current.refreshToken.reveal())),
                    fields.getOrDefault("oauth_client_id", current.clientId),
                    new SecretString(fields.getOrDefault("oauth_client_secret", current.clientSecret.reveal())));
        }

        @Override public String readAuthMethodId(GitHubCredentials credentials) {
            return credentials.authMethod.isEmpty() ? GitHubClient.PUBLIC_METHOD : credentials.authMethod;
        }
    }
}
