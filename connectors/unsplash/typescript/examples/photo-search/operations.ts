// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetCollectionStep,
  newGetRandomPhotoStep,
  newGetTopicStep,
  newGetUserStep,
  newListCollectionPhotosStep,
  newListCollectionsStep,
  newListPhotosStep,
  newListTopicPhotosStep,
  newListTopicsStep,
  newListUserPhotosStep,
  newSearchCollectionsStep,
  newSearchUsersStep,
  newTrackPhotoDownloadStep,
  type Collection,
  type CollectionList,
  type CollectionPage,
  type Connection,
  type GetCollectionInput,
  type GetRandomPhotoInput,
  type GetTopicInput,
  type GetUserInput,
  type ListCollectionPhotosInput,
  type ListCollectionsInput,
  type ListPhotosInput,
  type ListTopicPhotosInput,
  type ListTopicsInput,
  type ListUserPhotosInput,
  type Photo,
  type PhotoList,
  type SearchCollectionsInput,
  type SearchUsersInput,
  type Topic,
  type TopicList,
  type TrackPhotoDownloadInput,
  type TrackedPhotoDownload,
  type User,
  type UserPage,
} from '@superdurable/connector-unsplash';

const ConnectionName = 'unsplash';


/** List photos from the public editorial feed. */
export class ListPhotosFlow implements Flow<ListPhotosInput> {
  private readonly completed = new ListPhotosCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListPhotosTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPhotosInput> {
    const operation = newListPhotosStep<ListPhotosInput>({
      stepType: 'UnsplashListPhotos',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'List photos from the public editorial feed.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListPhotosCompleted implements Step<QueryResult<PhotoList>> {
  getStepType(): string { return 'UnsplashListPhotosCompleted'; }
  execute(_context: Context, result: QueryResult<PhotoList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one randomly selected public photo. */
export class GetRandomPhotoFlow implements Flow<GetRandomPhotoInput> {
  private readonly completed = new GetRandomPhotoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashGetRandomPhotoTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRandomPhotoInput> {
    const operation = newGetRandomPhotoStep<GetRandomPhotoInput>({
      stepType: 'UnsplashGetRandomPhoto',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Read one randomly selected public photo.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the found result."
class GetRandomPhotoCompleted implements Step<QueryResult<Photo>> {
  getStepType(): string { return 'UnsplashGetRandomPhotoCompleted'; }
  execute(_context: Context, result: QueryResult<Photo>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search public photo collections. */
export class SearchCollectionsFlow implements Flow<SearchCollectionsInput> {
  private readonly completed = new SearchCollectionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashSearchCollectionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchCollectionsInput> {
    const operation = newSearchCollectionsStep<SearchCollectionsInput>({
      stepType: 'UnsplashSearchCollections',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Search public photo collections.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the searched result."
class SearchCollectionsCompleted implements Step<QueryResult<CollectionPage>> {
  getStepType(): string { return 'UnsplashSearchCollectionsCompleted'; }
  execute(_context: Context, result: QueryResult<CollectionPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List public photo collections. */
export class ListCollectionsFlow implements Flow<ListCollectionsInput> {
  private readonly completed = new ListCollectionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListCollectionsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCollectionsInput> {
    const operation = newListCollectionsStep<ListCollectionsInput>({
      stepType: 'UnsplashListCollections',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'List public photo collections.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListCollectionsCompleted implements Step<QueryResult<CollectionList>> {
  getStepType(): string { return 'UnsplashListCollectionsCompleted'; }
  execute(_context: Context, result: QueryResult<CollectionList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one public photo collection. */
export class GetCollectionFlow implements Flow<GetCollectionInput> {
  private readonly completed = new GetCollectionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashGetCollectionTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCollectionInput> {
    const operation = newGetCollectionStep<GetCollectionInput>({
      stepType: 'UnsplashGetCollection',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Read one public photo collection.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the found result."
class GetCollectionCompleted implements Step<QueryResult<Collection>> {
  getStepType(): string { return 'UnsplashGetCollectionCompleted'; }
  execute(_context: Context, result: QueryResult<Collection>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List photos in a public collection. */
export class ListCollectionPhotosFlow implements Flow<ListCollectionPhotosInput> {
  private readonly completed = new ListCollectionPhotosCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListCollectionPhotosTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCollectionPhotosInput> {
    const operation = newListCollectionPhotosStep<ListCollectionPhotosInput>({
      stepType: 'UnsplashListCollectionPhotos',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'List photos in a public collection.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListCollectionPhotosCompleted implements Step<QueryResult<PhotoList>> {
  getStepType(): string { return 'UnsplashListCollectionPhotosCompleted'; }
  execute(_context: Context, result: QueryResult<PhotoList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a public photographer profile. */
export class GetUserFlow implements Flow<GetUserInput> {
  private readonly completed = new GetUserCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashGetUserTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetUserInput> {
    const operation = newGetUserStep<GetUserInput>({
      stepType: 'UnsplashGetUser',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Read a public photographer profile.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the found result."
class GetUserCompleted implements Step<QueryResult<User>> {
  getStepType(): string { return 'UnsplashGetUserCompleted'; }
  execute(_context: Context, result: QueryResult<User>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a photographer's public photos. */
export class ListUserPhotosFlow implements Flow<ListUserPhotosInput> {
  private readonly completed = new ListUserPhotosCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListUserPhotosTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListUserPhotosInput> {
    const operation = newListUserPhotosStep<ListUserPhotosInput>({
      stepType: 'UnsplashListUserPhotos',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: "List a photographer's public photos." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListUserPhotosCompleted implements Step<QueryResult<PhotoList>> {
  getStepType(): string { return 'UnsplashListUserPhotosCompleted'; }
  execute(_context: Context, result: QueryResult<PhotoList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Search public photographer profiles. */
export class SearchUsersFlow implements Flow<SearchUsersInput> {
  private readonly completed = new SearchUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashSearchUsersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SearchUsersInput> {
    const operation = newSearchUsersStep<SearchUsersInput>({
      stepType: 'UnsplashSearchUsers',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Search public photographer profiles.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the searched result."
class SearchUsersCompleted implements Step<QueryResult<UserPage>> {
  getStepType(): string { return 'UnsplashSearchUsersCompleted'; }
  execute(_context: Context, result: QueryResult<UserPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List public Unsplash topics. */
export class ListTopicsFlow implements Flow<ListTopicsInput> {
  private readonly completed = new ListTopicsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListTopicsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTopicsInput> {
    const operation = newListTopicsStep<ListTopicsInput>({
      stepType: 'UnsplashListTopics',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'List public Unsplash topics.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListTopicsCompleted implements Step<QueryResult<TopicList>> {
  getStepType(): string { return 'UnsplashListTopicsCompleted'; }
  execute(_context: Context, result: QueryResult<TopicList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a public topic by its ID or slug. */
export class GetTopicFlow implements Flow<GetTopicInput> {
  private readonly completed = new GetTopicCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashGetTopicTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetTopicInput> {
    const operation = newGetTopicStep<GetTopicInput>({
      stepType: 'UnsplashGetTopic',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Read a public topic by its ID or slug.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the found result."
class GetTopicCompleted implements Step<QueryResult<Topic>> {
  getStepType(): string { return 'UnsplashGetTopicCompleted'; }
  execute(_context: Context, result: QueryResult<Topic>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List public photos for one topic. */
export class ListTopicPhotosFlow implements Flow<ListTopicPhotosInput> {
  private readonly completed = new ListTopicPhotosCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashListTopicPhotosTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTopicPhotosInput> {
    const operation = newListTopicPhotosStep<ListTopicPhotosInput>({
      stepType: 'UnsplashListTopicPhotos',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'List public photos for one topic.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the listed result."
class ListTopicPhotosCompleted implements Step<QueryResult<PhotoList>> {
  getStepType(): string { return 'UnsplashListTopicPhotosCompleted'; }
  execute(_context: Context, result: QueryResult<PhotoList>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Track a download-like action in Unsplash. */
export class TrackPhotoDownloadFlow implements Flow<TrackPhotoDownloadInput> {
  private readonly completed = new TrackPhotoDownloadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'UnsplashTrackPhotoDownloadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TrackPhotoDownloadInput> {
    const operation = newTrackPhotoDownloadStep<TrackPhotoDownloadInput>({
      stepType: 'UnsplashTrackPhotoDownload',
      annotations: { groupId: 'unsplash', groupLabel: 'Unsplash',
        explanation: 'Track a download-like action in Unsplash.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      tracked: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:unsplash group-label:"Unsplash"
// dex:explanation text:"Return the tracked result."
class TrackPhotoDownloadCompleted implements Step<MutationResult<TrackedPhotoDownload>> {
  getStepType(): string { return 'UnsplashTrackPhotoDownloadCompleted'; }
  execute(_context: Context, result: MutationResult<TrackedPhotoDownload>): StepDecision {
    return gracefulComplete(result.value);
  }
}
