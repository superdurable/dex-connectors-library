// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.databind.JsonNode;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.time.Duration;
import java.util.Map;

final class DeleteRecordOperation implements Mutation<DeleteRecordInput, DeletedRecord> {
  private final AirtableClient client;
  private final MutationDefinition definition =
      AirtableClient.definition("deleteRecord", MutationDefinition.class);

  DeleteRecordOperation(AirtableClient client) {
    this.client = client;
    definition.validate();
  }

  @Override
  public MutationDefinition definition() {
    return definition;
  }

  @Override
  public String idempotencyKey(CallId id, DeleteRecordInput input) {
    return id.value();
  }

  @Override
  public MutationAttempt<DeletedRecord> invoke(Call call, DeleteRecordInput input)
      throws InterruptedException {
    RecordExchange exchange = RecordExchange.send(client, call, input, "DELETE");
    if (exchange.kind != null) {
      boolean repeated = call.getContext() != null && call.getContext().getAttempt() > 1;
      Failure failure = new Failure(exchange.kind, "airtable", "deleteRecord", exchange.message);
      if (exchange.branch.isEmpty()
          || exchange.branch.equals("invalidResponse")
          || (exchange.status != 0 && (repeated || !exchange.hasDefiniteRefusal()))
          || (repeated
              && exchange.branch.equals("defect")
              && exchange.kind == FailureKind.AUTHENTICATION))
        return MutationAttempt.retry(failure, exchange.delay);
      if (exchange.branch.equals("notFound"))
        return MutationAttempt.branch(
            "alreadyAbsent", new DeletedRecord(input.recordId), exchange.receipt, failure);
      return MutationAttempt.branch(
          exchange.branch, new DeletedRecord(""), exchange.receipt, failure);
    }
    try {
      JsonNode confirmation = AirtableClient.JSON.readTree(exchange.body);
      String id = null;
      boolean deleted = false;
      if (confirmation != null && confirmation.isObject()) {
        java.util.Iterator<Map.Entry<String, JsonNode>> fields = confirmation.fields();
        while (fields.hasNext()) {
          Map.Entry<String, JsonNode> field = fields.next();
          if (field.getKey().equalsIgnoreCase("id")) id = field.getValue().textValue();
          if (field.getKey().equalsIgnoreCase("deleted"))
            deleted = field.getValue().isBoolean() && field.getValue().booleanValue();
        }
      }
      if (deleted && input.recordId.equals(id))
        return MutationAttempt.branch("deleted", new DeletedRecord(id), exchange.receipt, null);
    } catch (IOException malformed) {
      /* An invalid confirmation can follow an applied deletion. */
    }
    return MutationAttempt.retry(
        new Failure(
            FailureKind.PROTOCOL,
            "airtable",
            "deleteRecord",
            "Invalid Airtable deletion confirmation"),
        Duration.ZERO);
  }
}
