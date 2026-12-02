// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  type Connection,
  type AssignIssueInput,
  type CreateOrganizationInput,
  type CreateProjectInput,
  type CreateReleaseInput,
  type CreateTeamInput,
  type DeleteIssueInput,
  type DeleteProjectInput,
  type DeleteReleaseInput,
  type DeleteTeamInput,
  type DeletedIssue,
  type DeletedProject,
  type DeletedRelease,
  type DeletedTeam,
  type GetIssueEventInput,
  type GetOrganizationInput,
  type GetProjectEventInput,
  type GetProjectInput,
  type GetReleaseInput,
  type GetTeamInput,
  type Issue,
  type IssueEvent,
  type IssueEventPage,
  type ListIssueEventsInput,
  type ListOrganizationsInput,
  type ListProjectEventsInput,
  type ListProjectsInput,
  type ListReleasesInput,
  type ListTeamsInput,
  type Organization,
  type OrganizationPage,
  type Project,
  type ProjectPage,
  type Release,
  type ReleasePage,
  type RenameProjectInput,
  type Team,
  type TeamPage,
  type UpdateIssueInput,
  type UpdateOrganizationInput,
  type UpdateProjectInput,
  type UpdateReleaseInput,
  type UpdateTeamInput,
  newCreateTeamStep,
  newGetTeamStep,
  newListTeamsStep,
  newUpdateTeamStep,
  newDeleteTeamStep,
  newCreateReleaseStep,
  newGetReleaseStep,
  newListReleasesStep,
  newUpdateReleaseStep,
  newDeleteReleaseStep,
  newCreateProjectStep,
  newAssignIssueStep,
  newDeleteIssueStep,
  newRenameProjectStep,
  newDeleteProjectStep,
  newListIssueEventsStep,
  newGetIssueEventStep,
  newListProjectsStep,
  newGetProjectStep,
  newListOrganizationsStep,
  newCreateOrganizationStep,
  newGetOrganizationStep,
  newUpdateOrganizationStep,
  newUpdateIssueStep,
  newUpdateProjectStep,
  newListProjectEventsStep,
  newGetProjectEventStep,
} from '@superdurable/connector-sentry';

const ConnectionName = 'sentry-issue-review';


/** Create a named team with an explicit slug in an organization. */
export class CreateTeamFlow implements Flow<CreateTeamInput> {
  private readonly completed = new CreateTeamCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryCreateTeamTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<CreateTeamInput> {
    const operation = newCreateTeamStep<CreateTeamInput>({
      stepType: 'SentryCreateTeam',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Create a named team with an explicit slug in an organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class CreateTeamCompleted implements Step<MutationResult<Team>> {
  getStepType(): string { return 'SentryCreateTeamCompleted'; }
  execute(context: Context, result: MutationResult<Team>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve a team by organization and slug. */
export class GetTeamFlow implements Flow<GetTeamInput> {
  private readonly completed = new GetTeamCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetTeamTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetTeamInput> {
    const operation = newGetTeamStep<GetTeamInput>({
      stepType: 'SentryGetTeam',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve a team by organization and slug." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetTeamCompleted implements Step<QueryResult<Team>> {
  getStepType(): string { return 'SentryGetTeamCompleted'; }
  execute(context: Context, result: QueryResult<Team>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List an organization's teams with cursor and search query. */
export class ListTeamsFlow implements Flow<ListTeamsInput> {
  private readonly completed = new ListTeamsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListTeamsTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListTeamsInput> {
    const operation = newListTeamsStep<ListTeamsInput>({
      stepType: 'SentryListTeams',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List an organization's teams with cursor and search query." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListTeamsCompleted implements Step<QueryResult<TeamPage>> {
  getStepType(): string { return 'SentryListTeamsCompleted'; }
  execute(context: Context, result: QueryResult<TeamPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a team's slug and name. */
export class UpdateTeamFlow implements Flow<UpdateTeamInput> {
  private readonly completed = new UpdateTeamCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryUpdateTeamTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<UpdateTeamInput> {
    const operation = newUpdateTeamStep<UpdateTeamInput>({
      stepType: 'SentryUpdateTeam',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Replace a team's slug and name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class UpdateTeamCompleted implements Step<MutationResult<Team>> {
  getStepType(): string { return 'SentryUpdateTeamCompleted'; }
  execute(context: Context, result: MutationResult<Team>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Schedule a team for deletion. */
export class DeleteTeamFlow implements Flow<DeleteTeamInput> {
  private readonly completed = new DeleteTeamCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryDeleteTeamTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<DeleteTeamInput> {
    const operation = newDeleteTeamStep<DeleteTeamInput>({
      stepType: 'SentryDeleteTeam',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Schedule a team for deletion." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class DeleteTeamCompleted implements Step<MutationResult<DeletedTeam>> {
  getStepType(): string { return 'SentryDeleteTeamCompleted'; }
  execute(context: Context, result: MutationResult<DeletedTeam>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a versioned release for one organization project. */
export class CreateReleaseFlow implements Flow<CreateReleaseInput> {
  private readonly completed = new CreateReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryCreateReleaseTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<CreateReleaseInput> {
    const operation = newCreateReleaseStep<CreateReleaseInput>({
      stepType: 'SentryCreateRelease',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Create a versioned release for one organization project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class CreateReleaseCompleted implements Step<MutationResult<Release>> {
  getStepType(): string { return 'SentryCreateReleaseCompleted'; }
  execute(context: Context, result: MutationResult<Release>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve one organization release by version. */
export class GetReleaseFlow implements Flow<GetReleaseInput> {
  private readonly completed = new GetReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetReleaseTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetReleaseInput> {
    const operation = newGetReleaseStep<GetReleaseInput>({
      stepType: 'SentryGetRelease',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve one organization release by version." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetReleaseCompleted implements Step<QueryResult<Release>> {
  getStepType(): string { return 'SentryGetReleaseCompleted'; }
  execute(context: Context, result: QueryResult<Release>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one organization’s releases with a cursor and query filter. */
export class ListReleasesFlow implements Flow<ListReleasesInput> {
  private readonly completed = new ListReleasesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListReleasesTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListReleasesInput> {
    const operation = newListReleasesStep<ListReleasesInput>({
      stepType: 'SentryListReleases',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List one organization’s releases with a cursor and query filter." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListReleasesCompleted implements Step<QueryResult<ReleasePage>> {
  getStepType(): string { return 'SentryListReleasesCompleted'; }
  execute(context: Context, result: QueryResult<ReleasePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace selected release metadata and status by version. */
export class UpdateReleaseFlow implements Flow<UpdateReleaseInput> {
  private readonly completed = new UpdateReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryUpdateReleaseTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<UpdateReleaseInput> {
    const operation = newUpdateReleaseStep<UpdateReleaseInput>({
      stepType: 'SentryUpdateRelease',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Replace selected release metadata and status by version." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class UpdateReleaseCompleted implements Step<MutationResult<Release>> {
  getStepType(): string { return 'SentryUpdateReleaseCompleted'; }
  execute(context: Context, result: MutationResult<Release>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one release by version. */
export class DeleteReleaseFlow implements Flow<DeleteReleaseInput> {
  private readonly completed = new DeleteReleaseCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryDeleteReleaseTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<DeleteReleaseInput> {
    const operation = newDeleteReleaseStep<DeleteReleaseInput>({
      stepType: 'SentryDeleteRelease',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Permanently delete one release by version." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class DeleteReleaseCompleted implements Step<MutationResult<DeletedRelease>> {
  getStepType(): string { return 'SentryDeleteReleaseCompleted'; }
  execute(context: Context, result: MutationResult<DeletedRelease>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a project under one Sentry team with a stable slug. */
export class CreateProjectFlow implements Flow<CreateProjectInput> {
  private readonly completed = new CreateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryCreateProjectTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<CreateProjectInput> {
    const operation = newCreateProjectStep<CreateProjectInput>({
      stepType: 'SentryCreateProject',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Create a project under one Sentry team with a stable slug." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class CreateProjectCompleted implements Step<MutationResult<Project>> {
  getStepType(): string { return 'SentryCreateProjectCompleted'; }
  execute(context: Context, result: MutationResult<Project>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Set an issue's assignee to a Sentry user or team. */
export class AssignIssueFlow implements Flow<AssignIssueInput> {
  private readonly completed = new AssignIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryAssignIssueTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<AssignIssueInput> {
    const operation = newAssignIssueStep<AssignIssueInput>({
      stepType: 'SentryAssignIssue',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Set an issue's assignee to a Sentry user or team." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      assigned: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class AssignIssueCompleted implements Step<MutationResult<Issue>> {
  getStepType(): string { return 'SentryAssignIssueCompleted'; }
  execute(context: Context, result: MutationResult<Issue>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Queue a Sentry issue for deletion. */
export class DeleteIssueFlow implements Flow<DeleteIssueInput> {
  private readonly completed = new DeleteIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryDeleteIssueTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<DeleteIssueInput> {
    const operation = newDeleteIssueStep<DeleteIssueInput>({
      stepType: 'SentryDeleteIssue',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Queue a Sentry issue for deletion." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class DeleteIssueCompleted implements Step<MutationResult<DeletedIssue>> {
  getStepType(): string { return 'SentryDeleteIssueCompleted'; }
  execute(context: Context, result: MutationResult<DeletedIssue>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a Sentry project's display name. */
export class RenameProjectFlow implements Flow<RenameProjectInput> {
  private readonly completed = new RenameProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryRenameProjectTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<RenameProjectInput> {
    const operation = newRenameProjectStep<RenameProjectInput>({
      stepType: 'SentryRenameProject',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Replace a Sentry project's display name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      renamed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class RenameProjectCompleted implements Step<MutationResult<Project>> {
  getStepType(): string { return 'SentryRenameProjectCompleted'; }
  execute(context: Context, result: MutationResult<Project>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Queue a Sentry project for deletion. */
export class DeleteProjectFlow implements Flow<DeleteProjectInput> {
  private readonly completed = new DeleteProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryDeleteProjectTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<DeleteProjectInput> {
    const operation = newDeleteProjectStep<DeleteProjectInput>({
      stepType: 'SentryDeleteProject',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Queue a Sentry project for deletion." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class DeleteProjectCompleted implements Step<MutationResult<DeletedProject>> {
  getStepType(): string { return 'SentryDeleteProjectCompleted'; }
  execute(context: Context, result: MutationResult<DeletedProject>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List recorded events for one issue. */
export class ListIssueEventsFlow implements Flow<ListIssueEventsInput> {
  private readonly completed = new ListIssueEventsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListIssueEventsTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListIssueEventsInput> {
    const operation = newListIssueEventsStep<ListIssueEventsInput>({
      stepType: 'SentryListIssueEvents',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List recorded events for one issue." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListIssueEventsCompleted implements Step<QueryResult<IssueEventPage>> {
  getStepType(): string { return 'SentryListIssueEventsCompleted'; }
  execute(context: Context, result: QueryResult<IssueEventPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve a recorded issue event by ID or latest selector. */
export class GetIssueEventFlow implements Flow<GetIssueEventInput> {
  private readonly completed = new GetIssueEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetIssueEventTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetIssueEventInput> {
    const operation = newGetIssueEventStep<GetIssueEventInput>({
      stepType: 'SentryGetIssueEvent',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve a recorded issue event by ID or latest selector." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetIssueEventCompleted implements Step<QueryResult<IssueEvent>> {
  getStepType(): string { return 'SentryGetIssueEventCompleted'; }
  execute(context: Context, result: QueryResult<IssueEvent>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List projects in one organization. */
export class ListProjectsFlow implements Flow<ListProjectsInput> {
  private readonly completed = new ListProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListProjectsTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListProjectsInput> {
    const operation = newListProjectsStep<ListProjectsInput>({
      stepType: 'SentryListProjects',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List projects in one organization." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListProjectsCompleted implements Step<QueryResult<ProjectPage>> {
  getStepType(): string { return 'SentryListProjectsCompleted'; }
  execute(context: Context, result: QueryResult<ProjectPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve one organization project. */
export class GetProjectFlow implements Flow<GetProjectInput> {
  private readonly completed = new GetProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetProjectTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetProjectInput> {
    const operation = newGetProjectStep<GetProjectInput>({
      stepType: 'SentryGetProject',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve one organization project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetProjectCompleted implements Step<QueryResult<Project>> {
  getStepType(): string { return 'SentryGetProjectCompleted'; }
  execute(context: Context, result: QueryResult<Project>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List organizations available to the token. */
export class ListOrganizationsFlow implements Flow<ListOrganizationsInput> {
  private readonly completed = new ListOrganizationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListOrganizationsTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListOrganizationsInput> {
    const operation = newListOrganizationsStep<ListOrganizationsInput>({
      stepType: 'SentryListOrganizations',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List organizations available to the token." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListOrganizationsCompleted implements Step<QueryResult<OrganizationPage>> {
  getStepType(): string { return 'SentryListOrganizationsCompleted'; }
  execute(context: Context, result: QueryResult<OrganizationPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Sentry organization for the connected user. */
export class CreateOrganizationFlow implements Flow<CreateOrganizationInput> {
  private readonly completed = new CreateOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryCreateOrganizationTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<CreateOrganizationInput> {
    const operation = newCreateOrganizationStep<CreateOrganizationInput>({
      stepType: 'SentryCreateOrganization',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Create a Sentry organization for the connected user." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class CreateOrganizationCompleted implements Step<MutationResult<Organization>> {
  getStepType(): string { return 'SentryCreateOrganizationCompleted'; }
  execute(context: Context, result: MutationResult<Organization>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve one organization visible to the token. */
export class GetOrganizationFlow implements Flow<GetOrganizationInput> {
  private readonly completed = new GetOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetOrganizationTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetOrganizationInput> {
    const operation = newGetOrganizationStep<GetOrganizationInput>({
      stepType: 'SentryGetOrganization',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve one organization visible to the token." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetOrganizationCompleted implements Step<QueryResult<Organization>> {
  getStepType(): string { return 'SentryGetOrganizationCompleted'; }
  execute(context: Context, result: QueryResult<Organization>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace an organization's slug and display name. */
export class UpdateOrganizationFlow implements Flow<UpdateOrganizationInput> {
  private readonly completed = new UpdateOrganizationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryUpdateOrganizationTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<UpdateOrganizationInput> {
    const operation = newUpdateOrganizationStep<UpdateOrganizationInput>({
      stepType: 'SentryUpdateOrganization',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Replace an organization's slug and display name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class UpdateOrganizationCompleted implements Step<MutationResult<Organization>> {
  getStepType(): string { return 'SentryUpdateOrganizationCompleted'; }
  execute(context: Context, result: MutationResult<Organization>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Set selected absolute Sentry issue fields. */
export class UpdateIssueFlow implements Flow<UpdateIssueInput> {
  private readonly completed = new UpdateIssueCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryUpdateIssueTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<UpdateIssueInput> {
    const operation = newUpdateIssueStep<UpdateIssueInput>({
      stepType: 'SentryUpdateIssue',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Set selected absolute Sentry issue fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class UpdateIssueCompleted implements Step<MutationResult<Issue>> {
  getStepType(): string { return 'SentryUpdateIssueCompleted'; }
  execute(context: Context, result: MutationResult<Issue>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Set selected absolute Sentry project fields. */
export class UpdateProjectFlow implements Flow<UpdateProjectInput> {
  private readonly completed = new UpdateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryUpdateProjectTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<UpdateProjectInput> {
    const operation = newUpdateProjectStep<UpdateProjectInput>({
      stepType: 'SentryUpdateProject',
      inputCodec: exactIntegerJSONCodec<UpdateProjectInput>(),
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Set selected absolute Sentry project fields." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class UpdateProjectCompleted implements Step<MutationResult<Project>> {
  getStepType(): string { return 'SentryUpdateProjectCompleted'; }
  execute(context: Context, result: MutationResult<Project>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one project page of Sentry error events. */
export class ListProjectEventsFlow implements Flow<ListProjectEventsInput> {
  private readonly completed = new ListProjectEventsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryListProjectEventsTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<ListProjectEventsInput> {
    const operation = newListProjectEventsStep<ListProjectEventsInput>({
      stepType: 'SentryListProjectEvents',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "List one project page of Sentry error events." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class ListProjectEventsCompleted implements Step<QueryResult<IssueEventPage>> {
  getStepType(): string { return 'SentryListProjectEventsCompleted'; }
  execute(context: Context, result: QueryResult<IssueEventPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Retrieve one event by its project and event ID. */
export class GetProjectEventFlow implements Flow<GetProjectEventInput> {
  private readonly completed = new GetProjectEventCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SentryGetProjectEventTypeScript'; }
  /** Register the Sentry operation and completion Steps. */
  getSteps(): StepList<GetProjectEventInput> {
    const operation = newGetProjectEventStep<GetProjectEventInput>({
      stepType: 'SentryGetProjectEvent',
      annotations: { groupId: 'sentry', groupLabel: 'Sentry', explanation: "Retrieve one event by its project and event ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:sentry group-label:"Sentry"
// dex:explanation text:"Return the successful result."
class GetProjectEventCompleted implements Step<QueryResult<IssueEvent>> {
  getStepType(): string { return 'SentryGetProjectEventCompleted'; }
  execute(context: Context, result: QueryResult<IssueEvent>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
