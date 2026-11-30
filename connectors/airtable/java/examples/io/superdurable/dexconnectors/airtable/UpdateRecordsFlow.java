// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Set the supplied fields on records in one Airtable table. */
public final class UpdateRecordsFlow implements Flow<UpdateRecordsInput> {
  private final MutationStep<
          UpdateRecordsInput, UpdateRecordsInput, UpdatedRecords, UpdateRecordsResult>
      mutation;
  private final ReturnUpdatedRecords complete = new ReturnUpdatedRecords();

  /** Bind the Airtable mutation when the Worker registers this Flow. */
  public UpdateRecordsFlow(Mutation<UpdateRecordsInput, UpdatedRecords> operation) {
    mutation =
        new MutationStep<
            UpdateRecordsInput, UpdateRecordsInput, UpdatedRecords, UpdateRecordsResult>(
            RecordSteps.newUpdateRecordsStep(
                    "UpdateRecords",
                    UpdateRecordsInput.class,
                    new StepAnnotations(
                        "records",
                        "Airtable record metadata",
                        "Set the supplied fields on records in one Airtable table."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input -> input)
                .branch("updated", ReturnUpdatedRecords.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableUpdateRecords";
  }

  @Override
  public StepList<UpdateRecordsInput> getSteps() {
    return StepList.startStep(mutation).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnUpdatedRecords implements Step<UpdateRecordsResult> {
    @Override
    public Class<UpdateRecordsResult> getInputType() {
      return UpdateRecordsResult.class;
    }

    @Override
    public StepDecision execute(Context context, UpdateRecordsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
