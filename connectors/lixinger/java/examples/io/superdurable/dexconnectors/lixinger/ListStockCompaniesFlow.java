// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.lixinger.StockCompanySteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read listing metadata for the selected stock codes. */
public final class ListStockCompaniesFlow implements Flow<ListStockCompaniesInput> {
    private final QueryStep<
                    ListStockCompaniesInput,
                    ListStockCompaniesInput,
                    ListStockCompaniesOutput,
                    ListStockCompaniesResult>
            query;
    private final ReturnListStockCompaniesOutput complete = new ReturnListStockCompaniesOutput();

    /** Bind the Lixinger query when the Worker registers this Flow. */
    public ListStockCompaniesFlow(
            Query<ListStockCompaniesInput, ListStockCompaniesOutput> operation) {
        query =
                new QueryStep<
                        ListStockCompaniesInput,
                        ListStockCompaniesInput,
                        ListStockCompaniesOutput,
                        ListStockCompaniesResult>(
                        StockCompanySteps.newListStockCompaniesStep(
                                        "ListStockCompanies",
                                        ListStockCompaniesInput.class,
                                        new StepAnnotations(
                                                "lixinger",
                                                "Lixinger",
                                                "Read listing metadata for the selected stock"
                                                    + " codes."),
                                        operation,
                                        new ConnectionRef("lixinger", "lixinger"),
                                        input -> input)
                                .branch("listed", ReturnListStockCompaniesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaLixingerListStockCompanies";
    }

    @Override
    public StepList<ListStockCompaniesInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:lixinger group-label:"Lixinger"
    // dex:explanation text:"Return the listStockCompanies result."
    public static final class ReturnListStockCompaniesOutput
            implements Step<ListStockCompaniesResult> {
        @Override
        public Class<ListStockCompaniesResult> getInputType() {
            return ListStockCompaniesResult.class;
        }

        @Override
        public StepDecision execute(Context context, ListStockCompaniesResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
