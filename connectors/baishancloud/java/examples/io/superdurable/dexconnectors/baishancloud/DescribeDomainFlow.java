// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.baishancloud;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.baishancloud.BaishanCloudSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the domain detail. */
public final class DescribeDomainFlow implements Flow<DescribeDomainInput> {
    private final QueryStep<
                    DescribeDomainInput,
                    DescribeDomainInput,
                    DomainDetail,
                    DescribeDomainResult>
            query;
    private final ReturnDomain complete = new ReturnDomain();

    /** Bind the BaishanCloud query when the Worker registers this Flow. */
    public DescribeDomainFlow(Query<DescribeDomainInput, DomainDetail> operation) {
        query =
                new QueryStep<
                        DescribeDomainInput,
                        DescribeDomainInput,
                        DomainDetail,
                        DescribeDomainResult>(
                        BaishanCloudSteps.newDescribeDomainStep(
                                        "DescribeDomain",
                                        DescribeDomainInput.class,
                                        new StepAnnotations(
                                                "domains", "Domains", "Read the domain detail."),
                                        operation,
                                        new ConnectionRef("baishancloud", "baishancloud"),
                                        input -> input)
                                .branch("found", ReturnDomain.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBaishanCloudDescribeDomain";
    }

    @Override
    public StepList<DescribeDomainInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:domains group-label:"Domains"
    // dex:explanation text:"Return the domain detail."
    public static final class ReturnDomain implements Step<DescribeDomainResult> {
        @Override
        public Class<DescribeDomainResult> getInputType() {
            return DescribeDomainResult.class;
        }

        @Override
        public StepDecision execute(Context context, DescribeDomainResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
