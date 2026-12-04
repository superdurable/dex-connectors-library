// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.databind.node.*;
import io.superdurable.dexconnectors.sdk.SecretString;
import io.superdurable.dexconnectors.sdk.oauthtoken.CredentialFieldAccessor;
import io.superdurable.dexconnectors.sdk.projectconfig.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;
import java.util.*;

/** Google OAuth or Workspace delegated credential material, resolved outside Flow state. */
public final class CalendarCredentials {
  private final String method, clientId, user;
  private final SecretString clientSecret, refreshToken, key;
  final SecretString accessToken;

  private CalendarCredentials(
      String method,
      String id,
      SecretString secret,
      SecretString token,
      SecretString refresh,
      SecretString key,
      String user) {
    this.method = method;
    clientId = Objects.requireNonNull(id);
    clientSecret = Objects.requireNonNull(secret);
    accessToken = Objects.requireNonNull(token);
    refreshToken = Objects.requireNonNull(refresh);
    this.key = Objects.requireNonNull(key);
    this.user = Objects.requireNonNull(user);
  }

  /** Construct credentials for an interactive Google OAuth grant. */
  public static CalendarCredentials oauth(
      String clientId,
      SecretString clientSecret,
      SecretString accessToken,
      SecretString refreshToken) {
    return new CalendarCredentials(
        "google-oauth",
        clientId,
        clientSecret,
        accessToken,
        refreshToken,
        new SecretString(""),
        "");
  }

  /** Construct credentials for a Workspace domain-wide delegation grant. */
  public static CalendarCredentials delegated(
      SecretString serviceAccountKey, String user, SecretString accessToken) {
    return new CalendarCredentials(
        "workspace-domain-delegation",
        "",
        new SecretString(""),
        accessToken,
        new SecretString(""),
        serviceAccountKey,
        user);
  }

  /**
   * Resolve current credentials and persist refreshed tokens in the named Dex project connection.
   */
  static RefreshingProjectCredentialProvider<CalendarCredentials> fromProject(
      LoadedProject project, String name, String method) {
    return new RefreshingProjectCredentialProvider<>(
        project.getConnections(),
        new ConnectionKey("google-calendar", name),
        fields -> decode(fields, method),
        CalendarCredentials::encode,
        fields -> decode(fields, method));
  }

  private static ObjectNode encode(CalendarCredentials c) {
    ObjectNode out = JsonNodeFactory.instance.objectNode().put("auth_method", c.method);
    for (String name : FIELDS.getCredentialFieldNames()) {
      String value = FIELDS.readCredentialField(c, name);
      if (!value.isEmpty()) out.put(name, value);
    }
    return out;
  }

  private static CalendarCredentials decode(ObjectNode fields, String selectedMethod) {
    Map<String, String> values = new HashMap<>();
    fields
        .fields()
        .forEachRemaining(
            entry -> {
              if (!"auth_method".equals(entry.getKey())
                  && !FIELDS.getCredentialFieldNames().contains(entry.getKey()))
                throw new IllegalArgumentException("Unknown Google Calendar credential field");
              if (!entry.getValue().isNull()) {
                if (!entry.getValue().isTextual())
                  throw new IllegalArgumentException("Invalid Google Calendar credential field");
                values.put(entry.getKey(), entry.getValue().textValue());
              }
            });
    String method = values.getOrDefault("auth_method", "");
    if (method.isEmpty()) method = selectedMethod;
    if (method.isEmpty()) method = "google-oauth";
    if (!selectedMethod.isEmpty() && !selectedMethod.equals(method))
      throw new IllegalArgumentException("Stored Google Calendar method differs");
    if (!"google-oauth".equals(method) && !"workspace-domain-delegation".equals(method))
      throw new IllegalArgumentException("Unknown Google Calendar authorization method");
    return fromFields(method, values);
  }

  private static CalendarCredentials fromFields(String method, Map<String, String> m) {
    SecretString token = new SecretString(m.getOrDefault("access_token", ""));
    if ("workspace-domain-delegation".equals(method))
      return delegated(
          new SecretString(m.getOrDefault("service_account_key", "")),
          m.getOrDefault("delegated_user", ""),
          token);
    return oauth(
        m.getOrDefault("oauth_client_id", ""),
        new SecretString(m.getOrDefault("oauth_client_secret", "")),
        token,
        new SecretString(m.getOrDefault("refresh_token", "")));
  }

  boolean canRead() {
    return ProviderHttp.isHeaderSafeCredential(accessToken.reveal());
  }

  boolean containsSecret(String value) {
    for (SecretString item : Arrays.asList(accessToken, clientSecret, refreshToken, key)) {
      String key = item.reveal();
      if (!key.isEmpty() && value.contains(key)) return true;
    }
    return false;
  }

  static final CredentialFieldAccessor<CalendarCredentials> FIELDS =
      new CredentialFieldAccessor<CalendarCredentials>() {
        private final Set<String> fields =
            Collections.unmodifiableSet(
                new HashSet<>(
                    Arrays.asList(
                        "oauth_client_id",
                        "oauth_client_secret",
                        "access_token",
                        "refresh_token",
                        "service_account_key",
                        "delegated_user")));

        public Set<String> getCredentialFieldNames() {
          return fields;
        }

        public String readAuthMethodId(CalendarCredentials c) {
          return c.method;
        }

        public String readCredentialField(CalendarCredentials c, String field) {
          switch (field) {
            case "oauth_client_id":
              return c.clientId;
            case "oauth_client_secret":
              return c.clientSecret.reveal();
            case "access_token":
              return c.accessToken.reveal();
            case "refresh_token":
              return c.refreshToken.reveal();
            case "service_account_key":
              return c.key.reveal();
            case "delegated_user":
              return c.user;
            default:
              return "";
          }
        }

        public CalendarCredentials withCredentialFields(
            CalendarCredentials c, Map<String, String> replacements) {
          Map<String, String> values = new HashMap<>();
          for (String name : fields)
            values.put(name, replacements.getOrDefault(name, readCredentialField(c, name)));
          return fromFields(c.method, values);
        }
      };
}
