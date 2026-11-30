// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.kingsoftoffice;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

final class ListFolderFilesQuery implements Query<ListFolderFilesInput, ListFolderFilesOutput> {
  private static final String HEX = "0123456789ABCDEF";
  private static final DateTimeFormatter HTTP_DATE =
      DateTimeFormatter.ofPattern("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.US)
          .withZone(ZoneOffset.UTC);
  private final WpsClient client;
  private final QueryDefinition definition =
      WpsClient.definition("listFolderFiles", QueryDefinition.class);

  ListFolderFilesQuery(WpsClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ListFolderFilesOutput> invoke(Call call, ListFolderFilesInput input)
      throws InterruptedException {
    if (input == null
        || !resourceId(input.driveId)
        || !resourceId(input.parentId)
        || !printable(input.pageToken, 2048)) return branch("defect", FailureKind.VALIDATION);
    WpsCredentials keys;
    try {
      keys = client.credentials.resolve(call);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    if (keys == null
        || !resourceId(keys.appId)
        || keys.appKey.reveal().isEmpty()
        || !printable(keys.appKey.reveal(), 512))
      return branch("defect", FailureKind.AUTHENTICATION);
    try {
      String token = client.tokens.resolve(client, keys);
      String url =
          client.origin
              + "/v7/drives/"
              + escape(input.driveId, true)
              + "/files/"
              + escape(input.parentId, true)
              + "/children?page_size="
              + client.pageSize
              + (input.pageToken.isEmpty() ? "" : "&page_token=" + escape(input.pageToken, false));
      ProviderHttpRequest.Builder request =
          ProviderHttpRequest.newBuilder("GET", url)
              .header("Accept", "application/json")
              .header("Authorization", "Bearer " + token);
      if (client.signing) {
        String date = HTTP_DATE.format(Instant.now());
        URI uri = URI.create(url);
        request
            .header("Content-Type", "application/json")
            .header("X-Kso-Date", date)
            .header(
                "X-Kso-Authorization",
                signature(keys, uri.getRawPath() + "?" + uri.getRawQuery(), date));
      }
      WpsResponse response = WpsResponse.fetch(client, request.build());
      return page(response);
    } catch (WpsResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private QueryAttempt<ListFolderFilesOutput> page(WpsResponse response)
      throws WpsResponse.FailureResponse {
    Long code = WpsResponse.integer(response.wire, "code");
    if (code == null) throw WpsResponse.protocol();
    JsonNode data = WpsResponse.field(response.wire, "data");
    if (data != null && !data.isNull() && !data.isObject()) throw WpsResponse.protocol();
    JsonNode rows = data == null ? null : WpsResponse.field(data, "items");
    if (rows != null && !rows.isNull() && !rows.isArray()) throw WpsResponse.protocol();
    String cursor = data == null ? "" : WpsResponse.string(data, "next_page_token");
    List<FileMetadata> items = new ArrayList<>();
    if (rows != null && rows.isArray()) {
      if (code == 0 && rows.size() > client.pageSize) throw WpsResponse.protocol();
      for (JsonNode row : rows) {
        if (!row.isObject() && !row.isNull()) throw WpsResponse.protocol();
        String id = WpsResponse.string(row, "id"),
            name = WpsResponse.string(row, "name"),
            type = WpsResponse.string(row, "type");
        Long size = WpsResponse.integer(row, "size");
        if (code == 0) {
          if (id.isEmpty() || name.isEmpty() || type.isEmpty() || size == null || size < 0)
            throw WpsResponse.protocol();
          items.add(new FileMetadata(id, name, type, size));
        }
      }
    }
    if (code == 429000001L)
      return QueryAttempt.retry(failure(FailureKind.RATE_LIMIT), response.delay);
    if (code != 0)
      return branch(
          "providerRejected",
          code == 40100011 || code == 40100008
              ? FailureKind.AUTHENTICATION
              : code == 403000001 || code == 40300010
                  ? FailureKind.AUTHORIZATION
                  : code == 400000001
                      ? FailureKind.QUOTA_EXHAUSTED
                      : FailureKind.PROVIDER_REJECTION);
    if (rows == null || !rows.isArray() || cursor.getBytes(StandardCharsets.UTF_8).length > 2048)
      throw WpsResponse.protocol();
    return QueryAttempt.branch(
        "listed", new ListFolderFilesOutput(items, cursor), Receipt.empty(), null);
  }

  static String signature(WpsCredentials keys, String uri, String date) {
    try {
      Mac mac = Mac.getInstance("HmacSHA256");
      mac.init(
          new SecretKeySpec(keys.appKey.reveal().getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
      byte[] digest =
          mac.doFinal(
              ("KSO-1GET" + uri + "application/json" + date).getBytes(StandardCharsets.UTF_8));
      StringBuilder signature = new StringBuilder("KSO-1 ").append(keys.appId).append(':');
      for (byte value : digest) {
        signature
            .append(Character.forDigit((value & 255) >>> 4, 16))
            .append(Character.forDigit(value & 15, 16));
      }
      return signature.toString();
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException("Required HmacSHA256 unavailable", unavailable);
    }
  }

  static String escape(String value, boolean path) {
    StringBuilder encoded = new StringBuilder();
    for (int i = 0; i < value.length(); i++) {
      char c = value.charAt(i);
      if (Character.isLetterOrDigit(c)
          || "-._~".indexOf(c) >= 0
          || (path && "$&+:=@".indexOf(c) >= 0)) encoded.append(c);
      else encoded.append('%').append(HEX.charAt(c >>> 4)).append(HEX.charAt(c & 15));
    }
    return encoded.toString();
  }

  private static boolean resourceId(String value) {
    return !value.isEmpty()
        && printable(value, 256)
        && value.indexOf('/') < 0
        && value.indexOf('?') < 0
        && value.indexOf('#') < 0;
  }

  private static boolean printable(String value, int max) {
    return value.length() <= max && value.chars().allMatch(c -> c >= 33 && c <= 126);
  }

  private QueryAttempt<ListFolderFilesOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name,
        new ListFolderFilesOutput(Collections.emptyList(), ""),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "kingsoftoffice", "listFolderFiles", "WPS folder listing could not be completed");
  }
}
