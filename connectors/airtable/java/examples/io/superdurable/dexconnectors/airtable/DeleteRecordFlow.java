// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.DeleteRecordFlow.DeleteRecordRequest;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Delete one record by base, table, and record ID. */
public final class DeleteRecordFlow implements Flow<DeleteRecordRequest> {
  /** Form input for this Airtable Flow. */
  public static final class DeleteRecordRequest {
    /** Selected Airtable base ID. */
    public String baseId;

    /** Selected table name or ID. */
    public String tableIdOrName;

    /** Selected Airtable record ID. */
    public String recordId;
  }

  private final MutationStep<
          DeleteRecordRequest, DeleteRecordInput, DeletedRecord, DeleteRecordResult>
      mutation;
  private final ReturnDeletedRecord complete = new ReturnDeletedRecord();

  /** Bind the Airtable mutation when the Worker registers this Flow. */
  public DeleteRecordFlow(Mutation<DeleteRecordInput, DeletedRecord> operation) {
    mutation =
        new MutationStep<DeleteRecordRequest, DeleteRecordInput, DeletedRecord, DeleteRecordResult>(
            RecordSteps.newDeleteRecordStep(
                    "DeleteRecord",
                    DeleteRecordRequest.class,
                    new StepAnnotations(
                        "records",
                        "Airtable record metadata",
                        "Delete one record by base, table, and record ID."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input ->
                        new DeleteRecordInput(input.baseId, input.tableIdOrName, input.recordId))
                .branch("deleted", ReturnDeletedRecord.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableDeleteRecord";
  }

  @Override
  public StepList<DeleteRecordRequest> getSteps() {
    return StepList.startStep(mutation).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnDeletedRecord implements Step<DeleteRecordResult> {
    @Override
    public Class<DeleteRecordResult> getInputType() {
      return DeleteRecordResult.class;
    }

    @Override
    public StepDecision execute(Context context, DeleteRecordResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
