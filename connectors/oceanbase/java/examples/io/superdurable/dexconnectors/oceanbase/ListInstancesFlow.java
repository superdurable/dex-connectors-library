// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.oceanbase.OceanBaseSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** List one page of instances in the selected OceanBase Cloud project. */
public final class ListInstancesFlow implements Flow<ListInstancesInput> {
    private final QueryStep<
                    ListInstancesInput,
                    ListInstancesInput,
                    ListInstancesOutput,
                    ListInstancesResult>
            query;
    private final ReturnListInstancesOutput complete = new ReturnListInstancesOutput();

    /** Bind the OceanBase query when the Worker registers this Flow. */
    public ListInstancesFlow(Query<ListInstancesInput, ListInstancesOutput> operation) {
        query =
                new QueryStep<
                        ListInstancesInput,
                        ListInstancesInput,
                        ListInstancesOutput,
                        ListInstancesResult>(
                        OceanBaseSteps.newListInstancesStep(
                                        "ListInstances",
                                        ListInstancesInput.class,
                                        new StepAnnotations(
                                                "oceanbase",
                                                "OceanBase",
                                                "List one page of instances in the selected"
                                                    + " OceanBase Cloud project."),
                                        operation,
                                        new ConnectionRef("oceanbase", "oceanbase"),
                                        input -> input)
                                .branch("listed", ReturnListInstancesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaOceanBaseListInstances";
    }

    @Override
    public StepList<ListInstancesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:oceanbase group-label:"OceanBase"
    // dex:explanation text:"Return the selected OceanBase result."
    public static final class ReturnListInstancesOutput implements Step<ListInstancesResult> {
        @Override
        public Class<ListInstancesResult> getInputType() {
            return ListInstancesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListInstancesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
