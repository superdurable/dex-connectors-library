// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  type Connection,
  type AnswerCallbackQueryInput,
  type AnswerInlineQueryInput,
  type AnsweredQuery,
  type ChatActionResult,
  type ChatAdministrators,
  type ChatMemberSummary,
  type EditMessageTextInput,
  type GetChatInput,
  type GetChatMemberInput,
  type GetFileInput,
  type MessageActionResult,
  type MessageReferenceInput,
  type SendAnimationInput,
  type SendAudioInput,
  type SendChatActionInput,
  type SendDocumentInput,
  type SendLocationInput,
  type SendMediaGroupInput,
  type SendPhotoInput,
  type SendStickerInput,
  type SendVideoInput,
  type SentMessage,
  type SentMessages,
  type SetChatDescriptionInput,
  type SetChatTitleInput,
  type TelegramFile,
  newEditMessageTextStep,
  newDeleteMessageStep,
  newPinChatMessageStep,
  newUnpinChatMessageStep,
  newSendChatActionStep,
  newAnswerCallbackQueryStep,
  newAnswerInlineQueryStep,
  newGetFileStep,
  newGetChatAdministratorsStep,
  newGetChatMemberStep,
  newLeaveChatStep,
  newSetChatDescriptionStep,
  newSetChatTitleStep,
  newSendAnimationStep,
  newSendAudioStep,
  newSendDocumentStep,
  newSendPhotoStep,
  newSendStickerStep,
  newSendVideoStep,
  newSendLocationStep,
  newSendMediaGroupStep,
} from '@superdurable/connector-telegram';

const ConnectionName = 'telegram';


/** Replace the plain text of a bot-editable chat message. */
export class EditMessageTextFlow implements Flow<EditMessageTextInput> {
  private readonly completed = new EditMessageTextCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramEditMessageTextTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<EditMessageTextInput> {
    const operation = newEditMessageTextStep<EditMessageTextInput>({
      stepType: 'TelegramEditMessageText',
      inputCodec: exactIntegerJSONCodec<EditMessageTextInput>(),
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Replace the plain text of a bot-editable chat message." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      edited: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class EditMessageTextCompleted implements Step<MutationResult<MessageActionResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MessageActionResult>>();
  getStepType(): string { return 'TelegramEditMessageTextCompleted'; }
  execute(context: Context, result: MutationResult<MessageActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a chat message within Telegram's deletion limits. */
export class DeleteMessageFlow implements Flow<MessageReferenceInput> {
  private readonly completed = new DeleteMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramDeleteMessageTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<MessageReferenceInput> {
    const operation = newDeleteMessageStep<MessageReferenceInput>({
      stepType: 'TelegramDeleteMessage',
      inputCodec: exactIntegerJSONCodec<MessageReferenceInput>(),
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Delete a chat message within Telegram's deletion limits." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class DeleteMessageCompleted implements Step<MutationResult<MessageActionResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MessageActionResult>>();
  getStepType(): string { return 'TelegramDeleteMessageCompleted'; }
  execute(context: Context, result: MutationResult<MessageActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Add a message to the chat's pinned messages. */
export class PinChatMessageFlow implements Flow<MessageReferenceInput> {
  private readonly completed = new PinChatMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramPinChatMessageTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<MessageReferenceInput> {
    const operation = newPinChatMessageStep<MessageReferenceInput>({
      stepType: 'TelegramPinChatMessage',
      inputCodec: exactIntegerJSONCodec<MessageReferenceInput>(),
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Add a message to the chat's pinned messages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      pinned: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class PinChatMessageCompleted implements Step<MutationResult<MessageActionResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MessageActionResult>>();
  getStepType(): string { return 'TelegramPinChatMessageCompleted'; }
  execute(context: Context, result: MutationResult<MessageActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Remove one selected message from the chat's pinned messages. */
export class UnpinChatMessageFlow implements Flow<MessageReferenceInput> {
  private readonly completed = new UnpinChatMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramUnpinChatMessageTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<MessageReferenceInput> {
    const operation = newUnpinChatMessageStep<MessageReferenceInput>({
      stepType: 'TelegramUnpinChatMessage',
      inputCodec: exactIntegerJSONCodec<MessageReferenceInput>(),
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Remove one selected message from the chat's pinned messages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unpinned: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class UnpinChatMessageCompleted implements Step<MutationResult<MessageActionResult>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<MessageActionResult>>();
  getStepType(): string { return 'TelegramUnpinChatMessageCompleted'; }
  execute(context: Context, result: MutationResult<MessageActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Show a transient typing or upload status in a chat. */
export class SendChatActionFlow implements Flow<SendChatActionInput> {
  private readonly completed = new SendChatActionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendChatActionTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendChatActionInput> {
    const operation = newSendChatActionStep<SendChatActionInput>({
      stepType: 'TelegramSendChatAction',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Show a transient typing or upload status in a chat." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendChatActionCompleted implements Step<MutationResult<ChatActionResult>> {
  getStepType(): string { return 'TelegramSendChatActionCompleted'; }
  execute(context: Context, result: MutationResult<ChatActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Acknowledge a callback query and optionally show a notification. */
export class AnswerCallbackQueryFlow implements Flow<AnswerCallbackQueryInput> {
  private readonly completed = new AnswerCallbackQueryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramAnswerCallbackQueryTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<AnswerCallbackQueryInput> {
    const operation = newAnswerCallbackQueryStep<AnswerCallbackQueryInput>({
      stepType: 'TelegramAnswerCallbackQuery',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Acknowledge a callback query and optionally show a notification." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      answered: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class AnswerCallbackQueryCompleted implements Step<MutationResult<AnsweredQuery>> {
  getStepType(): string { return 'TelegramAnswerCallbackQueryCompleted'; }
  execute(context: Context, result: MutationResult<AnsweredQuery>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send up to 50 JSON inline results for an inline query. */
export class AnswerInlineQueryFlow implements Flow<AnswerInlineQueryInput> {
  private readonly completed = new AnswerInlineQueryCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramAnswerInlineQueryTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<AnswerInlineQueryInput> {
    const operation = newAnswerInlineQueryStep<AnswerInlineQueryInput>({
      stepType: 'TelegramAnswerInlineQuery',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send up to 50 JSON inline results for an inline query." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      answered: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class AnswerInlineQueryCompleted implements Step<MutationResult<AnsweredQuery>> {
  getStepType(): string { return 'TelegramAnswerInlineQueryCompleted'; }
  execute(context: Context, result: MutationResult<AnsweredQuery>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Telegram file metadata without constructing a token-bearing download URL. */
export class GetFileFlow implements Flow<GetFileInput> {
  private readonly completed = new GetFileCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramGetFileTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<GetFileInput> {
    const operation = newGetFileStep<GetFileInput>({
      stepType: 'TelegramGetFile',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Read Telegram file metadata without constructing a token-bearing download URL." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class GetFileCompleted implements Step<QueryResult<TelegramFile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TelegramFile>>();
  getStepType(): string { return 'TelegramGetFileCompleted'; }
  execute(context: Context, result: QueryResult<TelegramFile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read administrator user IDs and statuses without profile details. */
export class GetChatAdministratorsFlow implements Flow<GetChatInput> {
  private readonly completed = new GetChatAdministratorsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramGetChatAdministratorsTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<GetChatInput> {
    const operation = newGetChatAdministratorsStep<GetChatInput>({
      stepType: 'TelegramGetChatAdministrators',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Read administrator user IDs and statuses without profile details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class GetChatAdministratorsCompleted implements Step<QueryResult<ChatAdministrators>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ChatAdministrators>>();
  getStepType(): string { return 'TelegramGetChatAdministratorsCompleted'; }
  execute(context: Context, result: QueryResult<ChatAdministrators>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read a member's numeric user ID and status. */
export class GetChatMemberFlow implements Flow<GetChatMemberInput> {
  private readonly completed = new GetChatMemberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramGetChatMemberTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<GetChatMemberInput> {
    const operation = newGetChatMemberStep<GetChatMemberInput>({
      stepType: 'TelegramGetChatMember',
      inputCodec: exactIntegerJSONCodec<GetChatMemberInput>(),
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Read a member's numeric user ID and status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class GetChatMemberCompleted implements Step<QueryResult<ChatMemberSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ChatMemberSummary>>();
  getStepType(): string { return 'TelegramGetChatMemberCompleted'; }
  execute(context: Context, result: QueryResult<ChatMemberSummary>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Leave a group, supergroup, or channel accessible to the bot. */
export class LeaveChatFlow implements Flow<GetChatInput> {
  private readonly completed = new LeaveChatCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramLeaveChatTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<GetChatInput> {
    const operation = newLeaveChatStep<GetChatInput>({
      stepType: 'TelegramLeaveChat',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Leave a group, supergroup, or channel accessible to the bot." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      left: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class LeaveChatCompleted implements Step<MutationResult<ChatActionResult>> {
  getStepType(): string { return 'TelegramLeaveChatCompleted'; }
  execute(context: Context, result: MutationResult<ChatActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a chat's description. */
export class SetChatDescriptionFlow implements Flow<SetChatDescriptionInput> {
  private readonly completed = new SetChatDescriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSetChatDescriptionTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SetChatDescriptionInput> {
    const operation = newSetChatDescriptionStep<SetChatDescriptionInput>({
      stepType: 'TelegramSetChatDescription',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Replace a chat's description." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SetChatDescriptionCompleted implements Step<MutationResult<ChatActionResult>> {
  getStepType(): string { return 'TelegramSetChatDescriptionCompleted'; }
  execute(context: Context, result: MutationResult<ChatActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a chat's title. */
export class SetChatTitleFlow implements Flow<SetChatTitleInput> {
  private readonly completed = new SetChatTitleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSetChatTitleTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SetChatTitleInput> {
    const operation = newSetChatTitleStep<SetChatTitleInput>({
      stepType: 'TelegramSetChatTitle',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Replace a chat's title." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SetChatTitleCompleted implements Step<MutationResult<ChatActionResult>> {
  getStepType(): string { return 'TelegramSetChatTitleCompleted'; }
  execute(context: Context, result: MutationResult<ChatActionResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send animation to one bot-accessible chat with a bounded resend cap. */
export class SendAnimationFlow implements Flow<SendAnimationInput> {
  private readonly completed = new SendAnimationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendAnimationTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendAnimationInput> {
    const operation = newSendAnimationStep<SendAnimationInput>({
      stepType: 'TelegramSendAnimation',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send animation to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendAnimationCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendAnimationCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send audio to one bot-accessible chat with a bounded resend cap. */
export class SendAudioFlow implements Flow<SendAudioInput> {
  private readonly completed = new SendAudioCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendAudioTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendAudioInput> {
    const operation = newSendAudioStep<SendAudioInput>({
      stepType: 'TelegramSendAudio',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send audio to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendAudioCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendAudioCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send document to one bot-accessible chat with a bounded resend cap. */
export class SendDocumentFlow implements Flow<SendDocumentInput> {
  private readonly completed = new SendDocumentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendDocumentTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendDocumentInput> {
    const operation = newSendDocumentStep<SendDocumentInput>({
      stepType: 'TelegramSendDocument',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send document to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendDocumentCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendDocumentCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send photo to one bot-accessible chat with a bounded resend cap. */
export class SendPhotoFlow implements Flow<SendPhotoInput> {
  private readonly completed = new SendPhotoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendPhotoTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendPhotoInput> {
    const operation = newSendPhotoStep<SendPhotoInput>({
      stepType: 'TelegramSendPhoto',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send photo to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendPhotoCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendPhotoCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send sticker to one bot-accessible chat with a bounded resend cap. */
export class SendStickerFlow implements Flow<SendStickerInput> {
  private readonly completed = new SendStickerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendStickerTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendStickerInput> {
    const operation = newSendStickerStep<SendStickerInput>({
      stepType: 'TelegramSendSticker',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send sticker to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendStickerCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendStickerCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send video to one bot-accessible chat with a bounded resend cap. */
export class SendVideoFlow implements Flow<SendVideoInput> {
  private readonly completed = new SendVideoCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendVideoTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendVideoInput> {
    const operation = newSendVideoStep<SendVideoInput>({
      stepType: 'TelegramSendVideo',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send video to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendVideoCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendVideoCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send location to one bot-accessible chat with a bounded resend cap. */
export class SendLocationFlow implements Flow<SendLocationInput> {
  private readonly completed = new SendLocationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendLocationTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendLocationInput> {
    const operation = newSendLocationStep<SendLocationInput>({
      stepType: 'TelegramSendLocation',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send location to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendLocationCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'TelegramSendLocationCompleted'; }
  execute(context: Context, result: MutationResult<SentMessage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Send media group to one bot-accessible chat with a bounded resend cap. */
export class SendMediaGroupFlow implements Flow<SendMediaGroupInput> {
  private readonly completed = new SendMediaGroupCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'TelegramSendMediaGroupTypeScript'; }
  /** Register the Telegram operation and completion Steps. */
  getSteps(): StepList<SendMediaGroupInput> {
    const operation = newSendMediaGroupStep<SendMediaGroupInput>({
      stepType: 'TelegramSendMediaGroup',
      annotations: { groupId: 'telegram', groupLabel: 'Telegram', explanation: "Send media group to one bot-accessible chat with a bounded resend cap." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:telegram group-label:"Telegram"
// dex:explanation text:"Return the successful result."
class SendMediaGroupCompleted implements Step<MutationResult<SentMessages>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentMessages>>();
  getStepType(): string { return 'TelegramSendMediaGroupCompleted'; }
  execute(context: Context, result: MutationResult<SentMessages>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
