// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.ConnectionKey;
import io.superdurable.dexconnectors.sdk.projectconfig.LoadedProject;
import io.superdurable.dexconnectors.sdk.projectconfig.RefreshingProjectCredentialProvider;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/** OAuth material for a Jira Cloud grant. Keep it outside Flow input and output. */
public final class JiraCredentials {
    private final String clientId;
    private final SecretString clientSecret;
    private final SecretString refreshToken;
    final SecretString accessToken;

    /**
     * Build credential material for an Atlassian OAuth app and its token pair.
     *
     * @param clientId public OAuth app ID
     * @param clientSecret OAuth app secret
     * @param accessToken bearer credential used for provider calls
     * @param refreshToken rotating credential used to refresh the token pair
     */
    public JiraCredentials(String clientId, SecretString clientSecret, SecretString accessToken,
            SecretString refreshToken) {
        this.clientId = Objects.requireNonNull(clientId);
        this.clientSecret = Objects.requireNonNull(clientSecret);
        this.accessToken = Objects.requireNonNull(accessToken);
        this.refreshToken = Objects.requireNonNull(refreshToken);
    }

    /**
     * Resolve and refresh credentials for an installed Jira connection.
     *
     * @param project loaded project credential storage
     * @param name configured Jira connection name
     * @return the project-managed credential provider
     */
    public static RefreshingProjectCredentialProvider<JiraCredentials> fromProject(
            LoadedProject project, String name) {
        return new RefreshingProjectCredentialProvider<>(
                project.getConnections(), new ConnectionKey("jira", name),
                fields -> decode(fields, false), JiraCredentials::encode,
                fields -> decode(fields, true));
    }

    static final CredentialFieldAccessor<JiraCredentials> FIELDS =
            new CredentialFieldAccessor<JiraCredentials>() {
                private final Set<String> fields = Collections.unmodifiableSet(new HashSet<>(
                        Arrays.asList("oauth_client_id", "oauth_client_secret", "access_token", "refresh_token")));

                @Override public Set<String> getCredentialFieldNames() {
                    return fields;
                }

                @Override public String readAuthMethodId(JiraCredentials credentials) {
                    return "oauth2";
                }

                @Override public String readCredentialField(JiraCredentials credentials, String field) {
                    switch (field) {
                        case "oauth_client_id": return credentials.clientId;
                        case "oauth_client_secret": return credentials.clientSecret.reveal();
                        case "access_token": return credentials.accessToken.reveal();
                        case "refresh_token": return credentials.refreshToken.reveal();
                        default: return "";
                    }
                }

                @Override public JiraCredentials withCredentialFields(
                        JiraCredentials credentials, Map<String, String> replacements) {
                    Map<String, String> values = new HashMap<>();
                    for (String name : fields) {
                        values.put(name, replacements.getOrDefault(name, readCredentialField(credentials, name)));
                    }
                    return fromFields(values);
                }
            };

    boolean isAccessTokenValid() {
        return ProviderHttp.isHeaderSafeCredential(accessToken.reveal());
    }

    boolean containsSecret(String text) {
        for (SecretString secret : Arrays.asList(clientSecret, accessToken, refreshToken)) {
            String value = secret.reveal();
            if (!value.isEmpty() && text.contains(value)) return true;
        }
        return false;
    }

    private static ObjectNode encode(JiraCredentials credential) {
        ObjectNode fields = JsonNodeFactory.instance.objectNode().put("auth_method", "oauth2");
        for (String name : FIELDS.getCredentialFieldNames()) {
            String value = FIELDS.readCredentialField(credential, name);
            if (!value.isEmpty()) fields.put(name, value);
        }
        return fields;
    }

    private static JiraCredentials decode(ObjectNode fields, boolean shared) {
        Map<String, String> values = new HashMap<>();
        Iterator<Map.Entry<String, JsonNode>> entries = fields.fields();
        while (entries.hasNext()) {
            Map.Entry<String, JsonNode> field = entries.next();
            if (!FIELDS.getCredentialFieldNames().contains(field.getKey()) && !"auth_method".equals(field.getKey()))
                throw new IllegalArgumentException("Unknown Jira credential field");
            if (field.getValue().isNull()) continue;
            if (!field.getValue().isTextual()) throw new IllegalArgumentException("Invalid Jira credential field");
            values.put(field.getKey(), field.getValue().textValue());
        }
        String method = values.getOrDefault("auth_method", "");
        JiraCredentials credentials = fromFields(values);
        if ((!method.isEmpty() && !"oauth2".equals(method)) || (!shared && (credentials.clientId.isEmpty()
                || credentials.clientSecret.reveal().isEmpty() || credentials.refreshToken.reveal().isEmpty()))
                || !credentials.isAccessTokenValid()) {
            throw new IllegalArgumentException("Incomplete Jira credentials");
        }
        return credentials;
    }

    private static JiraCredentials fromFields(Map<String, String> values) {
        return new JiraCredentials(
                values.getOrDefault("oauth_client_id", ""),
                new SecretString(values.getOrDefault("oauth_client_secret", "")),
                new SecretString(values.getOrDefault("access_token", "")),
                new SecretString(values.getOrDefault("refresh_token", "")));
    }
}
