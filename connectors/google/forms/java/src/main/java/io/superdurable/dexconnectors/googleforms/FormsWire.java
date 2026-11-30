// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googleforms;

import com.fasterxml.jackson.core.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Supplier;

final class FormsWire {
    private static final JsonFactory JSON = new JsonFactory();

    private FormsWire() {}

    static IOException invalid() {
        return new IOException("Invalid Google Forms resource");
    }

    static <T extends Record> T document(byte[] body, Supplier<T> make) throws IOException {
        try (JsonParser parser = JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            parser.nextToken();
            T result = make.get();
            result.read(parser);
            if (parser.nextToken() != null) throw invalid();
            return result;
        }
    }

    abstract static class Record {
        final void read(JsonParser p) throws IOException {
            if (p.currentToken() == JsonToken.VALUE_NULL) return;
            if (p.currentToken() != JsonToken.START_OBJECT) throw invalid();
            while (p.nextToken() != JsonToken.END_OBJECT) {
                if (p.currentToken() != JsonToken.FIELD_NAME) throw invalid();
                String field =
                        p.currentName()
                                .replace('ſ', 's')
                                .replace('K', 'k')
                                .toLowerCase(Locale.ROOT);
                p.nextToken();
                readField(p, field);
            }
        }

        abstract void readField(JsonParser p, String name) throws IOException;
    }

    private static <T extends Record> T member(JsonParser p, T value, Supplier<T> make)
            throws IOException {
        if (value == null) value = make.get();
        value.read(p);
        return value;
    }

    private static <T extends Record> List<T> array(
            JsonParser p, List<T> previous, Supplier<T> make) throws IOException {
        if (p.currentToken() == JsonToken.VALUE_NULL) return Collections.emptyList();
        if (p.currentToken() != JsonToken.START_ARRAY) throw invalid();
        List<T> values = new ArrayList<>();
        while (p.nextToken() != JsonToken.END_ARRAY)
            values.add(
                    member(
                            p,
                            values.size() < previous.size() ? previous.get(values.size()) : null,
                            make));
        return values;
    }

    private static Map<String, Answer> answers(JsonParser p, Map<String, Answer> previous)
            throws IOException {
        if (p.currentToken() == JsonToken.VALUE_NULL) return new LinkedHashMap<>();
        if (p.currentToken() != JsonToken.START_OBJECT) throw invalid();
        while (p.nextToken() != JsonToken.END_OBJECT) {
            if (p.currentToken() != JsonToken.FIELD_NAME) throw invalid();
            String key = p.currentName();
            p.nextToken();
            previous.put(key, member(p, null, Answer::new));
        }
        return previous;
    }

    private static String text(JsonParser p) throws IOException {
        if (p.currentToken() != JsonToken.VALUE_STRING) throw invalid();
        return p.getText();
    }

    private static boolean bool(JsonParser p) throws IOException {
        if (!p.currentToken().isBoolean()) throw invalid();
        return p.getBooleanValue();
    }

    private static long integer(JsonParser p) throws IOException {
        if (p.currentToken() != JsonToken.VALUE_NUMBER_INT) throw invalid();
        return p.getLongValue();
    }

    private static double number(JsonParser p) throws IOException {
        if (!p.currentToken().isNumeric()) throw invalid();
        double value = p.getDoubleValue();
        if (!Double.isFinite(value)) throw invalid();
        return value;
    }

    private static Rfc3339NanoTimestamp time(JsonParser p) throws IOException {
        try {
            return Rfc3339NanoTimestamp.fromWire(text(p));
        } catch (IllegalArgumentException invalid) {
            throw invalid();
        }
    }

    static final class FormResource extends Record {
        String formId = "";
        FormInfo info = new FormInfo();
        Settings settings = new Settings();
        List<Item> items = Collections.emptyList();
        String revisionId = "";
        String responderUri = "";
        String linkedSheetId = "";
        PublishSettings publishSettings = null;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "formid":
                    if (!nil) formId = text(p);
                    break;
                case "info":
                    if (!nil) info = member(p, info, FormInfo::new);
                    break;
                case "settings":
                    if (!nil) settings = member(p, settings, Settings::new);
                    break;
                case "items":
                    items = array(p, items, Item::new);
                    break;
                case "revisionid":
                    if (!nil) revisionId = text(p);
                    break;
                case "responderuri":
                    if (!nil) responderUri = text(p);
                    break;
                case "linkedsheetid":
                    if (!nil) linkedSheetId = text(p);
                    break;
                case "publishsettings":
                    publishSettings = nil ? null : member(p, publishSettings, PublishSettings::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class FormInfo extends Record {
        String title = "";
        String documentTitle = "";
        String description = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "title":
                    if (!nil) title = text(p);
                    break;
                case "documenttitle":
                    if (!nil) documentTitle = text(p);
                    break;
                case "description":
                    if (!nil) description = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Settings extends Record {
        QuizSettings quizSettings = new QuizSettings();
        String emailCollectionType = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "quizsettings":
                    if (!nil) quizSettings = member(p, quizSettings, QuizSettings::new);
                    break;
                case "emailcollectiontype":
                    if (!nil) emailCollectionType = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class QuizSettings extends Record {
        boolean isQuiz = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "isquiz":
                    if (!nil) isQuiz = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class PublishSettings extends Record {
        Publishing publishState = null;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "publishstate":
                    publishState = nil ? null : member(p, publishState, Publishing::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Publishing extends Record {
        boolean isPublished = false;
        boolean isAcceptingResponses = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "ispublished":
                    if (!nil) isPublished = bool(p);
                    break;
                case "isacceptingresponses":
                    if (!nil) isAcceptingResponses = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Item extends Record {
        String itemId = "";
        String title = "";
        String description = "";
        QuestionItem questionItem = null;
        Group questionGroupItem = null;
        boolean pageBreakItem = false;
        boolean textItem = false;
        boolean imageItem = false;
        boolean videoItem = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "itemid":
                    if (!nil) itemId = text(p);
                    break;
                case "title":
                    if (!nil) title = text(p);
                    break;
                case "description":
                    if (!nil) description = text(p);
                    break;
                case "questionitem":
                    questionItem = nil ? null : member(p, questionItem, QuestionItem::new);
                    break;
                case "questiongroupitem":
                    questionGroupItem = nil ? null : member(p, questionGroupItem, Group::new);
                    break;
                case "pagebreakitem":
                    pageBreakItem = !nil;
                    p.skipChildren();
                    break;
                case "textitem":
                    textItem = !nil;
                    p.skipChildren();
                    break;
                case "imageitem":
                    imageItem = !nil;
                    p.skipChildren();
                    break;
                case "videoitem":
                    videoItem = !nil;
                    p.skipChildren();
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class QuestionItem extends Record {
        Question question = new Question();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "question":
                    if (!nil) question = member(p, question, Question::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Group extends Record {
        List<Question> questions = Collections.emptyList();
        Grid grid = null;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "questions":
                    questions = array(p, questions, Question::new);
                    break;
                case "grid":
                    grid = nil ? null : member(p, grid, Grid::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Grid extends Record {
        Choice columns = new Choice();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "columns":
                    if (!nil) columns = member(p, columns, Choice::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Choice extends Record {
        String type = "";
        List<ChoiceOption> options = Collections.emptyList();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "type":
                    if (!nil) type = text(p);
                    break;
                case "options":
                    options = array(p, options, ChoiceOption::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class ChoiceOption extends Record {
        String value = "";
        boolean isOther = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "value":
                    if (!nil) value = text(p);
                    break;
                case "isother":
                    if (!nil) isOther = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Question extends Record {
        String questionId = "";
        boolean required = false;
        Grading grading = null;
        Choice choiceQuestion = null;
        TextQuestion textQuestion = null;
        Scale scaleQuestion = null;
        DateQuestion dateQuestion = null;
        TimeQuestion timeQuestion = null;
        boolean fileUploadQuestion = false;
        Row rowQuestion = null;
        Rating ratingQuestion = null;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "questionid":
                    if (!nil) questionId = text(p);
                    break;
                case "required":
                    if (!nil) required = bool(p);
                    break;
                case "grading":
                    grading = nil ? null : member(p, grading, Grading::new);
                    break;
                case "choicequestion":
                    choiceQuestion = nil ? null : member(p, choiceQuestion, Choice::new);
                    break;
                case "textquestion":
                    textQuestion = nil ? null : member(p, textQuestion, TextQuestion::new);
                    break;
                case "scalequestion":
                    scaleQuestion = nil ? null : member(p, scaleQuestion, Scale::new);
                    break;
                case "datequestion":
                    dateQuestion = nil ? null : member(p, dateQuestion, DateQuestion::new);
                    break;
                case "timequestion":
                    timeQuestion = nil ? null : member(p, timeQuestion, TimeQuestion::new);
                    break;
                case "fileuploadquestion":
                    fileUploadQuestion = !nil;
                    p.skipChildren();
                    break;
                case "rowquestion":
                    rowQuestion = nil ? null : member(p, rowQuestion, Row::new);
                    break;
                case "ratingquestion":
                    ratingQuestion = nil ? null : member(p, ratingQuestion, Rating::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Grading extends Record {
        long pointValue = 0;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "pointvalue":
                    if (!nil) pointValue = integer(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class TextQuestion extends Record {
        boolean paragraph = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "paragraph":
                    if (!nil) paragraph = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Scale extends Record {
        long low = 0;
        long high = 0;
        String lowLabel = "";
        String highLabel = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "low":
                    if (!nil) low = integer(p);
                    break;
                case "high":
                    if (!nil) high = integer(p);
                    break;
                case "lowlabel":
                    if (!nil) lowLabel = text(p);
                    break;
                case "highlabel":
                    if (!nil) highLabel = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class DateQuestion extends Record {
        boolean includeTime = false;
        boolean includeYear = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "includetime":
                    if (!nil) includeTime = bool(p);
                    break;
                case "includeyear":
                    if (!nil) includeYear = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class TimeQuestion extends Record {
        boolean duration = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "duration":
                    if (!nil) duration = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Row extends Record {
        String title = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "title":
                    if (!nil) title = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Rating extends Record {
        long ratingScaleLevel = 0;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "ratingscalelevel":
                    if (!nil) ratingScaleLevel = integer(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class ResponseList extends Record {
        List<Response> responses = Collections.emptyList();
        String nextPageToken = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "responses":
                    responses = array(p, responses, Response::new);
                    break;
                case "nextpagetoken":
                    if (!nil) nextPageToken = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Response extends Record {
        String formId = "";
        String responseId = "";
        Rfc3339NanoTimestamp createTime = Rfc3339NanoTimestamp.ZERO;
        Rfc3339NanoTimestamp lastSubmittedTime = Rfc3339NanoTimestamp.ZERO;
        String respondentEmail = "";
        Double totalScore = null;
        Map<String, Answer> answers = new LinkedHashMap<>();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "formid":
                    if (!nil) formId = text(p);
                    break;
                case "responseid":
                    if (!nil) responseId = text(p);
                    break;
                case "createtime":
                    if (!nil) createTime = time(p);
                    break;
                case "lastsubmittedtime":
                    if (!nil) lastSubmittedTime = time(p);
                    break;
                case "respondentemail":
                    if (!nil) respondentEmail = text(p);
                    break;
                case "totalscore":
                    totalScore = nil ? null : number(p);
                    break;
                case "answers":
                    answers = answers(p, answers);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Answer extends Record {
        String questionId = "";
        Grade grade = null;
        Texts textAnswers = null;
        Files fileUploadAnswers = null;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "questionid":
                    if (!nil) questionId = text(p);
                    break;
                case "grade":
                    grade = nil ? null : member(p, grade, Grade::new);
                    break;
                case "textanswers":
                    textAnswers = nil ? null : member(p, textAnswers, Texts::new);
                    break;
                case "fileuploadanswers":
                    fileUploadAnswers = nil ? null : member(p, fileUploadAnswers, Files::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Grade extends Record {
        double score = 0;
        boolean correct = false;

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "score":
                    if (!nil) score = number(p);
                    break;
                case "correct":
                    if (!nil) correct = bool(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Texts extends Record {
        List<TextValue> answers = Collections.emptyList();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "answers":
                    answers = array(p, answers, TextValue::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class TextValue extends Record {
        String value = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "value":
                    if (!nil) value = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Files extends Record {
        List<File> answers = Collections.emptyList();

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "answers":
                    answers = array(p, answers, File::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class File extends Record {
        String fileId = "";
        String fileName = "";
        String mimeType = "";

        void readField(JsonParser p, String name) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (name) {
                case "fileid":
                    if (!nil) fileId = text(p);
                    break;
                case "filename":
                    if (!nil) fileName = text(p);
                    break;
                case "mimetype":
                    if (!nil) mimeType = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }
}
