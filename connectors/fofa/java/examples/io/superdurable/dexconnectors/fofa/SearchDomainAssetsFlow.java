// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.fofa;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the first page of assets for the selected DNS domain. */
public final class SearchDomainAssetsFlow implements Flow<SearchDomainAssetsFlow.Lookup> {
    private static final String CONNECTION_NAME = "fofa";
    private final Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> operation;

    /** Bind this Flow to the example's static FOFA connection. */
    public SearchDomainAssetsFlow(Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> operation) {
        this.operation = operation;
    }

    @Override public String getFlowType() {
        return "JavaFofaDomainAssets";
    }

    @Override public StepList<Lookup> getSteps() {
        return StepList.startStep(new ReadDomainAssets(operation));
    }

    @Override public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    /** Input for the FOFA domain search example. */
    public static final class Lookup {
        /** One DNS domain, without a URL scheme or wildcard. */
        public String domain;

        /** Create an input for the Dex JSON decoder. */
        public Lookup() {}
    }

    // dex:group group-id:fofa-domain group-label:"FOFA domain search"
    // dex:explanation text:"Read the first page of assets for the selected DNS domain."
    public static final class ReadDomainAssets implements Step<Lookup> {
        private final Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> operation;

        ReadDomainAssets(Query<SearchDomainAssetsInput, SearchDomainAssetsOutput> operation) {
            this.operation = operation;
        }

        @Override public Class<Lookup> getInputType() { return Lookup.class; }

        @Override public StepOptions getStepOptions() {
            return FofaExampleSteps.stepOptions(operation.definition().getStepDefaults());
        }

        @Override public StepDecision execute(Context context, Lookup input) {
            Call call = Call.forStep(context, new ConnectionRef("fofa", CONNECTION_NAME),
                    operation.definition().getOperation(), 1);
            SearchDomainAssetsInput request = new SearchDomainAssetsInput(input.domain);
            QueryResult<SearchDomainAssetsOutput> result = FofaExampleSteps.run(operation, call, request);
            if (!"found".equals(result.getBranch())) {
                return StepDecision.forceFail("FOFA selected " + result.getBranch());
            }
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
