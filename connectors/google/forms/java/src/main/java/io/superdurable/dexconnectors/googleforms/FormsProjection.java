// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import static io.superdurable.dexconnectors.googleforms.FormsWire.invalid;

import io.superdurable.dexconnectors.googleforms.FormsModels.*;
import io.superdurable.dexconnectors.googleforms.FormsWire.*;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.io.IOException;
import java.util.*;

final class FormsProjection {
    private FormsProjection() {}

    static Form form(byte[] body, String expected) throws IOException {
        FormResource f = FormsWire.document(body, FormResource::new);
        if (!expected.equals(f.formId)) throw invalid();
        List<FormItem> items = new ArrayList<>();
        Set<String> ids = new HashSet<>();
        for (Item i : f.items) {
            FormItem item = item(i);
            for (FormQuestion q : item.questions) if (!ids.add(q.questionId)) throw invalid();
            items.add(item);
        }
        Publishing p = f.publishSettings == null ? null : f.publishSettings.publishState;
        return new Form(
                f.formId,
                f.info.title,
                f.info.documentTitle,
                f.info.description,
                f.responderUri,
                f.linkedSheetId,
                f.revisionId,
                f.settings.quizSettings.isQuiz,
                f.settings.emailCollectionType,
                p == null ? null : new FormPublishState(p.isPublished, p.isAcceptingResponses),
                items);
    }

    private static FormItem item(Item i) throws IOException {
        if (i.itemId.isEmpty()) throw invalid();
        List<FormQuestion> questions = new ArrayList<>();
        List<String> kinds = new ArrayList<>();
        if (i.questionItem != null) {
            kinds.add("question");
            questions.add(question(i.questionItem.question, i.itemId, i.title, null));
        }
        if (i.questionGroupItem != null) {
            kinds.add("questionGroup");
            Group group = i.questionGroupItem;
            for (Question q : group.questions)
                questions.add(
                        question(
                                q,
                                i.itemId,
                                q.rowQuestion == null ? "" : q.rowQuestion.title,
                                group.grid == null ? null : group.grid.columns));
        }
        if (i.pageBreakItem) kinds.add("pageBreak");
        if (i.textItem) kinds.add("text");
        if (i.imageItem) kinds.add("image");
        if (i.videoItem) kinds.add("video");
        if (kinds.size() > 1) throw invalid();
        return new FormItem(
                i.itemId,
                kinds.isEmpty() ? "unknown" : kinds.get(0),
                i.title,
                i.description,
                questions);
    }

    private static FormQuestion question(Question q, String item, String title, Choice columns)
            throws IOException {
        if (q.questionId.isEmpty()) throw invalid();
        List<String> types = new ArrayList<>();
        List<FormChoice> choices = new ArrayList<>();
        FormScale scale = null;
        if (q.choiceQuestion != null) types.add(choiceKind(q.choiceQuestion, false, choices));
        if (q.textQuestion != null) types.add(q.textQuestion.paragraph ? "paragraph" : "shortText");
        if (q.scaleQuestion != null) {
            types.add("scale");
            Scale s = q.scaleQuestion;
            scale = new FormScale(s.low, s.high, s.lowLabel, s.highLabel);
        }
        if (q.dateQuestion != null) types.add("date");
        if (q.timeQuestion != null) types.add("time");
        if (q.ratingQuestion != null) types.add("rating");
        if (q.fileUploadQuestion) types.add("fileUpload");
        if (q.rowQuestion != null)
            types.add(columns == null ? "unknown" : choiceKind(columns, true, choices));
        if (types.size() > 1) throw invalid();
        return new FormQuestion(
                q.questionId,
                item,
                title,
                types.isEmpty() ? "unknown" : types.get(0),
                q.required,
                choices,
                scale,
                q.ratingQuestion == null ? 0 : q.ratingQuestion.ratingScaleLevel,
                q.dateQuestion != null && q.dateQuestion.includeYear,
                q.dateQuestion != null && q.dateQuestion.includeTime,
                q.timeQuestion != null && q.timeQuestion.duration,
                q.grading == null ? 0 : q.grading.pointValue);
    }

    private static String choiceKind(Choice c, boolean grid, List<FormChoice> output) {
        for (ChoiceOption o : c.options) output.add(new FormChoice(o.value, o.isOther));
        switch (c.type) {
            case "RADIO":
                return grid ? "radioGrid" : "radio";
            case "CHECKBOX":
                return grid ? "checkboxGrid" : "checkbox";
            case "DROP_DOWN":
                return grid ? "unknown" : "dropDown";
            default:
                return "unknown";
        }
    }

    static FormResponse response(byte[] body, String form, String id) throws IOException {
        Response r = FormsWire.document(body, Response::new);
        if (!id.equals(r.responseId)) throw invalid();
        return response(r, form);
    }

    static ResponsePage page(byte[] body, String form, long size) throws IOException {
        ResponseList page = FormsWire.document(body, ResponseList::new);
        if (page.responses.size() > size) throw invalid();
        List<FormResponse> values = new ArrayList<>();
        Set<String> ids = new HashSet<>();
        for (Response r : page.responses) {
            if (!ids.add(r.responseId)) throw invalid();
            values.add(response(r, form));
        }
        return new ResponsePage(form, values, page.nextPageToken);
    }

    private static FormResponse response(Response r, String form) throws IOException {
        if (!FormsClient.validId(r.responseId)
                || (!r.formId.isEmpty() && !r.formId.equals(form))
                || utc(r.lastSubmittedTime).isZero()) throw invalid();
        List<FormAnswer> output = new ArrayList<>();
        List<String> ids = new ArrayList<>(r.answers.keySet());
        // Go sorts UTF-8 strings by code point, including supplementary characters.
        ids.sort(
                (left, right) -> {
                    int l = 0, rr = 0;
                    while (l < left.length() && rr < right.length()) {
                        int a = left.codePointAt(l), b = right.codePointAt(rr);
                        if (a != b) return Integer.compare(a, b);
                        l += Character.charCount(a);
                        rr += Character.charCount(b);
                    }
                    return Integer.compare(left.length() - l, right.length() - rr);
                });
        for (String id : ids) {
            Answer a = r.answers.get(id);
            if (id.isEmpty() || (!a.questionId.isEmpty() && !a.questionId.equals(id)))
                throw invalid();
            List<String> values = new ArrayList<>();
            List<FormAnswerFile> files = new ArrayList<>();
            if (a.textAnswers != null)
                for (TextValue text : a.textAnswers.answers) values.add(text.value);
            if (a.fileUploadAnswers != null)
                for (FormsWire.File file : a.fileUploadAnswers.answers) {
                    if (!FormsClient.validId(file.fileId)) throw invalid();
                    files.add(new FormAnswerFile(file.fileId, file.fileName, file.mimeType));
                }
            output.add(
                    new FormAnswer(
                            id,
                            values,
                            files,
                            a.grade == null
                                    ? null
                                    : new FormAnswerGrade(a.grade.score, a.grade.correct)));
        }
        return new FormResponse(
                r.responseId,
                form,
                utc(r.createTime),
                utc(r.lastSubmittedTime),
                r.respondentEmail,
                r.totalScore,
                output);
    }

    static Rfc3339NanoTimestamp utc(Rfc3339NanoTimestamp time) {
        String wire = time.toWire();
        if (wire.endsWith("Z")) return time;
        int offsetStart = wire.length() - 6;
        int seconds =
                (Integer.parseInt(wire.substring(offsetStart + 1, offsetStart + 3)) * 60
                                + Integer.parseInt(wire.substring(offsetStart + 4)))
                        * 60;
        if (wire.charAt(offsetStart) == '-') seconds = -seconds;
        java.time.Instant local =
                java.time.LocalDateTime.parse(wire.substring(0, offsetStart))
                        .toInstant(java.time.ZoneOffset.UTC);
        return Rfc3339NanoTimestamp.fromInstant(local.minusSeconds(seconds));
    }
}
