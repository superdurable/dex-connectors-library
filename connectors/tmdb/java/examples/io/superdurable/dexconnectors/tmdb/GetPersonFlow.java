// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tmdb.GetPersonFlow.GetPersonRequest;
import io.superdurable.dexconnectors.tmdb.TMDBSteps.*;

/** Read one TMDB person by ID. */
public final class GetPersonFlow implements Flow<GetPersonRequest> {
    /** Values entered in Dex Web when starting this Flow. */
    public static final class GetPersonRequest {
        /** Positive TMDB record identifier. */
        public long id;
    }

    private final QueryStep<GetPersonRequest, GetPersonInput, Person, GetPersonResult> query;
    private final ReturnPerson complete = new ReturnPerson();

    /** Bind the TMDB query when the Worker registers this Flow. */
    public GetPersonFlow(Query<GetPersonInput, Person> operation) {
        query =
                new QueryStep<GetPersonRequest, GetPersonInput, Person, GetPersonResult>(
                        TMDBSteps.newGetPersonStep(
                                        "GetPerson",
                                        GetPersonRequest.class,
                                        new StepAnnotations(
                                                "get-person",
                                                "TMDB catalog",
                                                "Read one TMDB person by ID."),
                                        operation,
                                        new ConnectionRef("tmdb", "tmdb"),
                                        input -> new GetPersonInput(input.id))
                                .branch("found", ReturnPerson.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTMDBGetPerson";
    }

    @Override
    public StepList<GetPersonRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:get-person group-label:"TMDB catalog"
    // dex:explanation text:"Return the TMDB result."
    public static final class ReturnPerson implements Step<GetPersonResult> {
        @Override
        public Class<GetPersonResult> getInputType() {
            return GetPersonResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetPersonResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
