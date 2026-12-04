// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.airtable;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.airtable.RecordSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Merge records by stable field values in one Airtable table. */
public final class UpsertRecordsFlow implements Flow<UpsertRecordsInput> {
  private final MutationStep<
          UpsertRecordsInput, UpsertRecordsInput, UpsertedRecords, UpsertRecordsResult>
      mutation;
  private final ReturnUpsertedRecords complete = new ReturnUpsertedRecords();

  /** Bind the Airtable mutation when the Worker registers this Flow. */
  public UpsertRecordsFlow(Mutation<UpsertRecordsInput, UpsertedRecords> operation) {
    mutation =
        new MutationStep<
            UpsertRecordsInput, UpsertRecordsInput, UpsertedRecords, UpsertRecordsResult>(
            RecordSteps.newUpsertRecordsStep(
                    "UpsertRecords",
                    UpsertRecordsInput.class,
                    new StepAnnotations(
                        "records",
                        "Airtable record metadata",
                        "Merge records by stable field values in one Airtable table."),
                    operation,
                    new ConnectionRef("airtable", "airtable"),
                    input -> input)
                .branch("upserted", ReturnUpsertedRecords.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaAirtableUpsertRecords";
  }

  @Override
  public StepList<UpsertRecordsInput> getSteps() {
    return StepList.startStep(mutation).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:records group-label:"Airtable record metadata"
  // dex:explanation text:"Return the Airtable result."
  public static final class ReturnUpsertedRecords implements Step<UpsertRecordsResult> {
    @Override
    public Class<UpsertRecordsResult> getInputType() {
      return UpsertRecordsResult.class;
    }

    @Override
    public StepDecision execute(Context context, UpsertRecordsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
