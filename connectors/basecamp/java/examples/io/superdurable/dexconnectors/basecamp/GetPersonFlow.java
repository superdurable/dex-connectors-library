// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.basecamp.ResourceModels.*;
import io.superdurable.dexconnectors.basecamp.ResourceSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the selected person’s visible profile. */
public final class GetPersonFlow implements Flow<GetPersonInput> {
    private final QueryStep<GetPersonInput, GetPersonInput, Person, PersonResult> query;
    private final ReturnPerson complete = new ReturnPerson();

    /** Bind the Basecamp query when the Worker registers this Flow. */
    public GetPersonFlow(Query<GetPersonInput, Person> operation) {
        query =
                new QueryStep<GetPersonInput, GetPersonInput, Person, PersonResult>(
                        ResourceSteps.newGetPersonStep(
                                        "GetPerson",
                                        GetPersonInput.class,
                                        new StepAnnotations(
                                                "basecamp-resources",
                                                "Basecamp resources",
                                                "Read the selected person’s visible profile."),
                                        operation,
                                        new ConnectionRef("basecamp", "basecamp"),
                                        input -> input)
                                .branch("found", ReturnPerson.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaBasecampGetPerson";
    }

    @Override
    public StepList<GetPersonInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:basecamp-resources group-label:"Basecamp resources"
    // dex:explanation text:"Return the selected resource to the caller."
    public static final class ReturnPerson implements Step<PersonResult> {
        @Override
        public Class<PersonResult> getInputType() {
            return PersonResult.class;
        }

        @Override
        public StepDecision execute(Context context, PersonResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
