// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qiyuesuo;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.*;

final class ListContractsQuery implements Query<ListContractsInput, ListContractsOutput> {
  private final QiyuesuoClient client;
  private final QueryDefinition definition =
      QiyuesuoClient.definition("listContracts", QueryDefinition.class);

  ListContractsQuery(QiyuesuoClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<ListContractsOutput> invoke(Call call, ListContractsInput input)
      throws InterruptedException {
    QiyuesuoCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (!credentials.appToken.reveal().matches("[!-~]{1,512}")
          || !credentials.appSecret.reveal().matches("[!-~]{1,512}"))
        return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    if (input == null) return branch("defect", FailureKind.VALIDATION);
    long offset = input.offset;
    long limit = input.limit == 0 ? 20 : input.limit;
    if (offset < 0 || offset > 1000000 || limit < 1 || limit > 100)
      return branch("defect", FailureKind.VALIDATION);
    String timestamp = Long.toString(client.clock.millis());
    String nonce = client.nonce.get();
    String token = credentials.appToken.reveal();
    String material = token + credentials.appSecret.reveal() + timestamp + nonce;
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder(
                "GET",
                client.origin
                    + "/v2/contract/list?selectLimit="
                    + limit
                    + "&selectOffset="
                    + offset)
            .header("Accept", "application/json")
            .header("X-Qys-Open-Accesstoken", token)
            .header("X-Qys-Open-Timestamp", timestamp)
            .header("X-Qys-Open-Nonce", nonce)
            .header("X-Qys-Open-Signature", sign(material))
            .build();
    try {
      return page(QiyuesuoResponse.fetch(client, request), offset, limit);
    } catch (QiyuesuoResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private QueryAttempt<ListContractsOutput> page(JsonNode wire, long offset, long limit)
      throws QiyuesuoResponse.FailureResponse {
    String code = QiyuesuoResponse.string(wire, "responseCode");
    if (code.isEmpty()) throw QiyuesuoResponse.protocol();
    JsonNode result = QiyuesuoResponse.field(wire, "result");
    if (result != null && !result.isNull() && !result.isObject()) throw QiyuesuoResponse.protocol();
    Long total = result == null ? null : QiyuesuoResponse.integer(result, "totalCount");
    long totalCount = total == null ? 0 : total;
    JsonNode rows = result == null ? null : QiyuesuoResponse.field(result, "list");
    if (rows != null && !rows.isNull() && !rows.isArray()) throw QiyuesuoResponse.protocol();
    List<ContractSummary> contracts = new ArrayList<>();
    if (rows != null) {
      for (JsonNode row : rows) {
        if (!row.isNull() && !row.isObject()) throw QiyuesuoResponse.protocol();
        JsonNode id = QiyuesuoResponse.field(row, "id");
        String status = QiyuesuoResponse.string(row, "status");
        if (id != null
            && !id.isNull()
            && !id.isNumber()
            && !(id.isTextual()
                && id.textValue().matches("-?(0|[1-9][0-9]*)([.][0-9]+)?([eE][+-]?[0-9]+)?")))
          throw QiyuesuoResponse.protocol();
        if (!"00000000".equals(code)) continue;
        if (id == null || !id.asText().matches("[1-9][0-9]*") || !STATUSES.contains(status))
          throw QiyuesuoResponse.protocol();
        try {
          Long.parseLong(id.asText());
        } catch (NumberFormatException outOfRange) {
          throw QiyuesuoResponse.protocol();
        }
        contracts.add(new ContractSummary(id.asText(), status));
      }
    }
    switch (code) {
      case "00000000":
        break;
      case "11990006":
        return QueryAttempt.retry(failure(FailureKind.RATE_LIMIT), Duration.ZERO);
      case "21990001":
        return QueryAttempt.retry(failure(FailureKind.AVAILABILITY), Duration.ZERO);
      case "11990009":
      case "11990440":
      case "11990441":
      case "11990442":
      case "11990446":
      case "11990448":
        return branch("providerRejected", FailureKind.AUTHENTICATION);
      case "14990002":
      case "14990021":
      case "11990403":
      case "11990449":
        return branch("providerRejected", FailureKind.AUTHORIZATION);
      default:
        return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
    }
    long end = offset + contracts.size();
    if (rows == null
        || !rows.isArray()
        || contracts.size() > limit
        || totalCount < end
        || (end < totalCount && (contracts.isEmpty() || end > 1000000)))
      throw QiyuesuoResponse.protocol();
    return QueryAttempt.branch(
        "listed",
        new ListContractsOutput(contracts, totalCount, end < totalCount ? end : 0),
        Receipt.empty(),
        null);
  }

  private static final List<String> STATUSES =
      Arrays.asList(
          "DRAFT",
          "RECALLED",
          "SIGNING",
          "REJECTED",
          "COMPLETE",
          "EXPIRED",
          "FILLING",
          "INVALIDING",
          "INVALIDED",
          "FORCE_END");

  private static String sign(String material) {
    try {
      byte[] digest =
          MessageDigest.getInstance("MD5").digest(material.getBytes(StandardCharsets.US_ASCII));
      StringBuilder signature = new StringBuilder(32);
      for (byte value : digest) signature.append(String.format(Locale.ROOT, "%02x", value));
      return signature.toString();
    } catch (GeneralSecurityException unavailable) {
      throw new IllegalStateException("MD5 unavailable", unavailable);
    }
  }

  private static QueryAttempt<ListContractsOutput> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name,
        new ListContractsOutput(Collections.emptyList(), 0, 0),
        Receipt.empty(),
        failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind, "qiyuesuo", "listContracts", "Qiyuesuo contract listing could not be completed");
  }
}
