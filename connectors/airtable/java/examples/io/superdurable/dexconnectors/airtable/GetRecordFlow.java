// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.GetRecordFlow.GetRecordRequest;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read one record by base, table, and record ID. */
public final class GetRecordFlow implements Flow<GetRecordRequest> {
  /** Form input for this Airtable Flow. */
  public static final class GetRecordRequest {
    /** Selected Airtable base ID. */
    public String baseId;

    /** Selected table name or ID. */
    public String tableIdOrName;

    /** Selected Airtable record ID. */
    public String recordId;
  }

  private final QueryStep<GetRecordRequest, GetRecordInput, Record, GetRecordResult> query;
  private final ReturnRecord complete = new ReturnRecord();

  /** Bind the Airtable query when the Worker registers this Flow. */
  public GetRecordFlow(Query<GetRecordInput, Record> operation) {
    query =
        new QueryStep<GetRecordRequest, GetRecordInput, Record, GetRecordResult>(
            RecordSteps.newGetRecordStep(
                    "GetRecord",
                    GetRecordRequest.class,
                    new StepAnnotations(
                        "records",
                        "Airtable record metadata",
                        "Read one record by base, table, and record ID."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input -> new GetRecordInput(input.baseId, input.tableIdOrName, input.recordId))
                .branch("found", ReturnRecord.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableGetRecord";
  }

  @Override
  public StepList<GetRecordRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnRecord implements Step<GetRecordResult> {
    @Override
    public Class<GetRecordResult> getInputType() {
      return GetRecordResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetRecordResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
