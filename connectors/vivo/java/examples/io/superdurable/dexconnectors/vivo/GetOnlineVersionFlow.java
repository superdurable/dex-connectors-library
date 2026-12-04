// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.vivo;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.vivo.VivoSteps.*;

/** Read the published app version. */
public final class GetOnlineVersionFlow implements Flow<GetOnlineVersionFlow.PackageRequest> {
    /** Package selection entered when starting the example. */
    public static final class PackageRequest {
        /** Android package name used by the published app. */
        public String packageName;
    }

    private final QueryStep<
                    PackageRequest,
                    GetOnlineVersionInput,
                    GetOnlineVersionOutput,
                    GetOnlineVersionResult>
            query;
    private final ReturnOnlineVersion complete = new ReturnOnlineVersion();

    /** Bind the Vivo query when the Worker registers this Flow. */
    public GetOnlineVersionFlow(Query<GetOnlineVersionInput, GetOnlineVersionOutput> operation) {
        query =
                new QueryStep<
                        PackageRequest,
                        GetOnlineVersionInput,
                        GetOnlineVersionOutput,
                        GetOnlineVersionResult>(
                        VivoSteps.newGetOnlineVersionStep(
                                        "GetOnlineVersion",
                                        PackageRequest.class,
                                        new StepAnnotations(
                                                "vivo", "Vivo", "Read the published app version."),
                                        operation,
                                        new ConnectionRef("vivo", "vivo"),
                                        input -> new GetOnlineVersionInput(input.packageName))
                                .branch("found", ReturnOnlineVersion.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaVivoGetOnlineVersion";
    }

    @Override
    public StepList<PackageRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:vivo group-label:"Vivo"
    // dex:explanation text:"Return the published app version."
    public static final class ReturnOnlineVersion implements Step<GetOnlineVersionResult> {
        @Override
        public Class<GetOnlineVersionResult> getInputType() {
            return GetOnlineVersionResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetOnlineVersionResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
