// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lianlianpay;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.nio.charset.StandardCharsets;

final class QueryPaymentStatusQuery implements Query<QueryPaymentStatusInput, PaymentStatusResult> {
  private final LianLianPayClient client;
  private final QueryDefinition definition =
      LianLianPayClient.definition("queryPaymentStatus", QueryDefinition.class);

  QueryPaymentStatusQuery(LianLianPayClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public QueryDefinition definition() {
    return definition;
  }

  @Override
  public QueryAttempt<PaymentStatusResult> invoke(Call call, QueryPaymentStatusInput input)
      throws InterruptedException {
    if (input == null
        || input.merchantOrderId == null
        || !input.merchantOrderId.matches("[!-~]{1,32}"))
      return branch("defect", FailureKind.VALIDATION);
    LianLianPayCredentials credentials;
    try {
      credentials = client.credentials.resolve(call);
      if (credentials == null
          || credentials.merchantId == null
          || !credentials.merchantId.matches("[0-9]{16,18}")
          || credentials.privateKey == null) return branch("defect", FailureKind.AUTHENTICATION);
    } catch (java.io.IOException | RuntimeException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    String json =
        LianLianPayClient.JSON
            .createObjectNode()
            .put("mch_id", credentials.merchantId)
            .put("txn_seqno", input.merchantOrderId)
            .toString();
    byte[] body =
        json.replace("&", "\\u0026")
            .replace("<", "\\u003c")
            .replace(">", "\\u003e")
            .getBytes(StandardCharsets.UTF_8);
    String signature;
    try {
      signature = MerchantRequestSigner.sign(credentials.privateKey.reveal(), body);
    } catch (java.security.GeneralSecurityException | IllegalArgumentException invalid) {
      return branch("defect", FailureKind.AUTHENTICATION);
    }
    String timestamp =
        java.time.format.DateTimeFormatter.ofPattern("yyyyMMddHHmmss", java.util.Locale.ROOT)
            .withZone(java.time.ZoneOffset.ofHours(8))
            .format(client.clock.instant());
    ProviderHttpRequest request =
        ProviderHttpRequest.newBuilder(
                "POST", client.baseUrl + "/query/mch/v1/accp/txn/order-query")
            .header("Signature-Type", "RSA")
            .header("Signature-Data", signature)
            .header("Mch_id", credentials.merchantId)
            .header("Timestamp", timestamp)
            .header("Content-Type", "application/json;charset=utf-8")
            .header("Accept", "application/json")
            .body(body)
            .build();
    try {
      JsonNode wire = LianLianPayResponse.fetch(client, request);
      String code = LianLianPayResponse.string(wire, "ret_code"),
          order = LianLianPayResponse.string(wire, "txn_seqno"),
          status = LianLianPayResponse.string(wire, "txn_status");
      if (code.isEmpty()) throw LianLianPayResponse.protocol();
      if (!"0000".equals(code)) return branch("providerRejected", FailureKind.PROVIDER_REJECTION);
      if (!order.equals(input.merchantOrderId)
          || !java.util.Arrays.asList("SUCCESS", "FAILURE", "PROCESSING", "CLOSED", "CANCEL")
              .contains(status)) throw LianLianPayResponse.protocol();
      return QueryAttempt.branch(
          "found", new PaymentStatusResult(order, status), Receipt.empty(), null);
    } catch (LianLianPayResponse.FailureResponse failed) {
      return failed.branch.isEmpty()
          ? QueryAttempt.retry(failure(failed.kind), failed.delay)
          : branch(failed.branch, failed.kind);
    }
  }

  private static QueryAttempt<PaymentStatusResult> branch(String name, FailureKind kind) {
    return QueryAttempt.branch(
        name, new PaymentStatusResult("", ""), Receipt.empty(), failure(kind));
  }

  private static Failure failure(FailureKind kind) {
    return new Failure(
        kind,
        "lianlianpay",
        "queryPaymentStatus",
        "LianLianPay payment status query could not be completed");
  }
}
