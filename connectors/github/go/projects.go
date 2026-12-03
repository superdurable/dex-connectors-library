// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package github

import (
	"encoding/json"
	"errors"
	"math"
	"net/http"
	"net/url"
	"regexp"
	"strings"
	"time"
	"unicode/utf8"

	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const (
	addProjectItemOperationID      = "addProjectItem"
	setProjectItemFieldOperationID = "setProjectItemField"
	listProjectItemsOperationID    = "listProjectItems"
	defaultProjectItemPageSize     = 30
	// GitHub's GraphQL Int is 32-bit, so a project number above it cannot exist.
	maximumProjectNumber               = math.MaxInt32
	maximumProjectFieldNameCharacters  = 256
	maximumProjectTextValueCharacters  = 1024
	maximumProjectOptionNameCharacters = 256
	maximumProjectCursorBytes          = 1024
	maximumProjectContentURLBytes      = 2048
	maximumProjectValueBytes           = 4096
	maximumProjectRepositoryBytes      = 256
)

// The kinds of GitHub Project field the connector reads and sets.
const (
	// ProjectFieldKindText is a text field.
	ProjectFieldKindText = "text"
	// ProjectFieldKindNumber is a number field.
	ProjectFieldKindNumber = "number"
	// ProjectFieldKindDate is a date field holding a YYYY-MM-DD day.
	ProjectFieldKindDate = "date"
	// ProjectFieldKindSingleSelect is a single select field holding one named option.
	ProjectFieldKindSingleSelect = "singleSelect"
	// ProjectFieldKindIteration is an iteration field; listProjectItems reads it and setProjectItemField can
	// only clear it.
	ProjectFieldKindIteration = "iteration"
)

// The content types of a GitHub Project item.
const (
	// ProjectItemContentTypeIssue is an item that holds an issue.
	ProjectItemContentTypeIssue = "issue"
	// ProjectItemContentTypePullRequest is an item that holds a pull request.
	ProjectItemContentTypePullRequest = "pullRequest"
	// ProjectItemContentTypeDraftIssue is a draft issue that exists only in the project.
	ProjectItemContentTypeDraftIssue = "draftIssue"
	// ProjectItemContentTypeRedacted is an item whose content the connection cannot read.
	ProjectItemContentTypeRedacted = "redacted"
)

// GitHub GraphQL documents. Every language port sends them byte for byte, so conformance compares them.
const (
	projectContentByURLDocument     = `query($owner: String!, $number: Int!, $url: URI!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id } } } resource(url: $url) { __typename ... on Issue { id } ... on PullRequest { id } } }`
	projectContentByNodeIDDocument  = `query($owner: String!, $number: Int!, $contentId: ID!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id } } } node(id: $contentId) { __typename ... on Issue { id } ... on PullRequest { id } } }`
	addProjectItemDocument          = `mutation($projectId: ID!, $contentId: ID!) { addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) { item { id } } }`
	projectFieldsDocument           = `query($owner: String!, $number: Int!, $itemId: ID!) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id fields(first: 100) { nodes { ... on ProjectV2FieldCommon { id name dataType } ... on ProjectV2SingleSelectField { options { id name } } } } } } } node(id: $itemId) { ... on ProjectV2Item { id project { id } } } }`
	updateProjectItemFieldDocument  = `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!, $value: ProjectV2FieldValue!) { updateProjectV2ItemFieldValue(input: {projectId: $projectId, itemId: $itemId, fieldId: $fieldId, value: $value}) { projectV2Item { id } } }`
	clearProjectItemFieldDocument   = `mutation($projectId: ID!, $itemId: ID!, $fieldId: ID!) { clearProjectV2ItemFieldValue(input: {projectId: $projectId, itemId: $itemId, fieldId: $fieldId}) { projectV2Item { id } } }`
	listProjectItemsDocument        = `query($owner: String!, $number: Int!, $first: Int!, $after: String) { repositoryOwner(login: $owner) { ... on ProjectV2Owner { projectV2(number: $number) { id items(first: $first, after: $after) { pageInfo { hasNextPage endCursor } nodes { id type isArchived updatedAt content { __typename ... on Issue { id number url title state repository { nameWithOwner } } ... on PullRequest { id number url title state repository { nameWithOwner } } ... on DraftIssue { id title } } fieldValues(first: 50) { pageInfo { hasNextPage } nodes { __typename ... on ProjectV2ItemFieldTextValue { text field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldNumberValue { number field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldDateValue { date field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldSingleSelectValue { name optionId field { ... on ProjectV2FieldCommon { id name } } } ... on ProjectV2ItemFieldIterationValue { title iterationId startDate field { ... on ProjectV2FieldCommon { id name } } } } } } } } } } }`
	graphQLEndpointSuffix           = "/graphql"
	enterpriseRESTPathSuffix        = "/api/v3"
	enterpriseGraphQLEndpointSuffix = "/api/graphql"
)

var (
	projectNodeIDPattern = regexp.MustCompile(`^[A-Za-z0-9_=-]{1,128}$`)
	projectDatePattern   = regexp.MustCompile(`^\d{4}-\d{2}-\d{2}$`)
)

// AddProjectItemInput names a GitHub Project and the issue or pull request to add to it. Set exactly one of
// ContentURL and ContentNodeID.
type AddProjectItemInput struct {
	// Owner is the login of the user or organization that owns the project, as in
	// https://github.com/orgs/OWNER/projects/NUMBER or https://github.com/users/OWNER/projects/NUMBER.
	// Surrounding whitespace is ignored.
	Owner string `json:"owner"`
	// ProjectNumber is the positive project number shown in the project's URL.
	ProjectNumber int `json:"projectNumber"`
	// ContentURL is the GitHub web URL of the issue or pull request, such as
	// https://github.com/octocat/hello-world/issues/42.
	ContentURL string `json:"contentUrl,omitempty"`
	// ContentNodeID is GitHub's global node ID of the issue or pull request, such as CreatedIssue.NodeID.
	ContentNodeID string `json:"contentNodeId,omitempty"`
}

// AddedProjectItem identifies the project item that holds the content. Every other branch leaves it empty.
type AddedProjectItem struct {
	// ProjectID is GitHub's node ID of the project.
	ProjectID string `json:"projectId,omitempty"`
	// ItemID is GitHub's node ID of the project item, which setProjectItemField takes.
	ItemID string `json:"itemId,omitempty"`
	// ContentNodeID is GitHub's node ID of the issue or pull request on the item.
	ContentNodeID string `json:"contentNodeId,omitempty"`
}

// SetProjectItemFieldInput names one project item field and its new value. Set exactly one of Text, Number,
// Date, SingleSelectOptionName, and Clear.
type SetProjectItemFieldInput struct {
	// Owner is the login of the user or organization that owns the project. Surrounding whitespace is
	// ignored.
	Owner string `json:"owner"`
	// ProjectNumber is the positive project number shown in the project's URL.
	ProjectNumber int `json:"projectNumber"`
	// ItemID is GitHub's node ID of the project item, such as AddedProjectItem.ItemID or ProjectItem.ItemID.
	ItemID string `json:"itemId"`
	// FieldName is the field's name as the project shows it, such as Status, matched exactly after
	// surrounding whitespace is trimmed.
	FieldName string `json:"fieldName"`
	// Text sets a text field to at most 1024 characters; an empty text removes the value.
	Text *string `json:"text,omitempty"`
	// Number sets a number field to a finite number.
	Number *float64 `json:"number,omitempty"`
	// Date sets a date field to a YYYY-MM-DD day.
	Date string `json:"date,omitempty"`
	// SingleSelectOptionName sets a single select field to the option with this name, matched exactly after
	// surrounding whitespace is trimmed.
	SingleSelectOptionName string `json:"singleSelectOptionName,omitempty"`
	// Clear removes the value of a text, number, date, single select, or iteration field.
	Clear bool `json:"clear,omitempty"`
}

// UpdatedProjectItemField describes the field after the update. On every other branch only ItemID and
// FieldName are set, echoing the request.
type UpdatedProjectItemField struct {
	// ItemID echoes the requested project item node ID.
	ItemID string `json:"itemId"`
	// FieldName echoes the requested field name, trimmed.
	FieldName string `json:"fieldName"`
	// ProjectID is GitHub's node ID of the project.
	ProjectID string `json:"projectId,omitempty"`
	// FieldID is GitHub's node ID of the field.
	FieldID string `json:"fieldId,omitempty"`
	// FieldKind is the field's kind: text, number, date, singleSelect, or iteration.
	FieldKind string `json:"fieldKind,omitempty"`
	// SingleSelectOptionID is GitHub's ID of the option set on a single select field.
	SingleSelectOptionID string `json:"singleSelectOptionId,omitempty"`
	// Cleared reports that the field's value was removed.
	Cleared bool `json:"cleared"`
}

// ListProjectItemsInput selects one page of a GitHub Project's items in project order.
type ListProjectItemsInput struct {
	// Owner is the login of the user or organization that owns the project. Surrounding whitespace is
	// ignored.
	Owner string `json:"owner"`
	// ProjectNumber is the positive project number shown in the project's URL.
	ProjectNumber int `json:"projectNumber"`
	// PageSize is 1 through 100. Zero selects 30.
	PageSize int `json:"pageSize,omitempty"`
	// Cursor is the NextCursor of the previous page. Empty reads the first page.
	Cursor string `json:"cursor,omitempty"`
}

// ProjectItemPage is one page of project items. NextCursor is empty when no page follows.
type ProjectItemPage struct {
	// ProjectID is GitHub's node ID of the project.
	ProjectID string `json:"projectId"`
	// Items holds this page's items in project order, archived items included.
	Items []ProjectItem `json:"items"`
	// NextCursor reads the page that follows, or is empty when this is the last page.
	NextCursor string `json:"nextCursor"`
}

// ProjectItem is one project item with its content and field values.
type ProjectItem struct {
	// ItemID is GitHub's node ID of the project item.
	ItemID string `json:"itemId"`
	// ContentType is issue, pullRequest, draftIssue, or redacted for content the connection cannot read.
	ContentType string `json:"contentType"`
	// IsArchived reports an archived item.
	IsArchived bool `json:"isArchived"`
	// UpdatedAt is the item's last update time in UTC, including field value changes.
	UpdatedAt time.Time `json:"updatedAt"`
	// ContentNodeID is GitHub's node ID of the issue, pull request, or draft issue.
	ContentNodeID string `json:"contentNodeId,omitempty"`
	// Number is the issue or pull request number within its repository.
	Number int `json:"number,omitempty"`
	// URL is the issue or pull request web URL.
	URL string `json:"url,omitempty"`
	// Title is the content's title, bounded to 1024 bytes.
	Title string `json:"title,omitempty"`
	// State is open or closed for an issue, and open, closed, or merged for a pull request.
	State string `json:"state,omitempty"`
	// Repository is the owner/name of the issue's or pull request's repository.
	Repository string `json:"repository,omitempty"`
	// FieldValues holds the item's text, number, date, single select, and iteration values, one per field that
	// has a value. Other field kinds, such as labels and assignees, are left out.
	FieldValues []ProjectItemFieldValue `json:"fieldValues"`
	// FieldValuesTruncated reports that the item has more than 50 field values and FieldValues omits some.
	FieldValuesTruncated bool `json:"fieldValuesTruncated"`
}

// ProjectItemFieldValue is one field's value on a project item. Kind selects the fields that are set.
type ProjectItemFieldValue struct {
	// FieldID is GitHub's node ID of the field.
	FieldID string `json:"fieldId"`
	// FieldName is the field's name.
	FieldName string `json:"fieldName"`
	// Kind is text, number, date, singleSelect, or iteration.
	Kind string `json:"kind"`
	// Text is a text value, bounded to 4096 bytes. The Title field reads as text.
	Text string `json:"text,omitempty"`
	// Number is a number value.
	Number *float64 `json:"number,omitempty"`
	// Date is a date value as YYYY-MM-DD.
	Date string `json:"date,omitempty"`
	// SingleSelectOptionName is the selected option's name.
	SingleSelectOptionName string `json:"singleSelectOptionName,omitempty"`
	// SingleSelectOptionID is the selected option's ID.
	SingleSelectOptionID string `json:"singleSelectOptionId,omitempty"`
	// IterationTitle is the selected iteration's title.
	IterationTitle string `json:"iterationTitle,omitempty"`
	// IterationID is the selected iteration's ID.
	IterationID string `json:"iterationId,omitempty"`
	// IterationStartDate is the selected iteration's first day as YYYY-MM-DD.
	IterationStartDate string `json:"iterationStartDate,omitempty"`
}

// AddProjectItemOperation implements the addProjectItem Mutation.
type AddProjectItemOperation struct{ client *Client }

// SetProjectItemFieldOperation implements the setProjectItemField Mutation.
type SetProjectItemFieldOperation struct{ client *Client }

// ListProjectItemsOperation implements the listProjectItems Query.
type ListProjectItemsOperation struct{ client *Client }

type graphQLRequestBody struct {
	Query     string         `json:"query"`
	Variables map[string]any `json:"variables"`
}

type graphQLEnvelope struct {
	Data   json.RawMessage `json:"data"`
	Errors []graphQLError  `json:"errors"`
}

// graphQLError keeps only the classification fields; messages never leave the connector.
type graphQLError struct {
	Type       string `json:"type"`
	Extensions *struct {
		Code string `json:"code"`
	} `json:"extensions"`
}

type graphQLNode struct {
	ID string `json:"id"`
}

type graphQLTypedNode struct {
	TypeName string `json:"__typename"`
	ID       string `json:"id"`
}

type graphQLProjectOwner[P any] struct {
	ProjectV2 *P `json:"projectV2"`
}

type projectContentLookup struct {
	RepositoryOwner *graphQLProjectOwner[graphQLNode] `json:"repositoryOwner"`
	Resource        *graphQLTypedNode                 `json:"resource"`
	Node            *graphQLTypedNode                 `json:"node"`
}

type addProjectItemPayload struct {
	AddProjectV2ItemByID *struct {
		Item *graphQLNode `json:"item"`
	} `json:"addProjectV2ItemById"`
}

type projectFieldsLookup struct {
	RepositoryOwner *graphQLProjectOwner[projectWithFields] `json:"repositoryOwner"`
	Node            *struct {
		ID      string       `json:"id"`
		Project *graphQLNode `json:"project"`
	} `json:"node"`
}

type projectWithFields struct {
	ID     string `json:"id"`
	Fields *struct {
		Nodes []projectField `json:"nodes"`
	} `json:"fields"`
}

type projectField struct {
	ID       string                `json:"id"`
	Name     string                `json:"name"`
	DataType string                `json:"dataType"`
	Options  []projectSelectOption `json:"options"`
}

type projectSelectOption struct {
	ID   string `json:"id"`
	Name string `json:"name"`
}

type projectItemFieldPayload struct {
	UpdateProjectV2ItemFieldValue *projectItemFieldMutationResult `json:"updateProjectV2ItemFieldValue"`
	ClearProjectV2ItemFieldValue  *projectItemFieldMutationResult `json:"clearProjectV2ItemFieldValue"`
}

type projectItemFieldMutationResult struct {
	ProjectV2Item *graphQLNode `json:"projectV2Item"`
}

type projectItemsLookup struct {
	RepositoryOwner *graphQLProjectOwner[projectWithItems] `json:"repositoryOwner"`
}

type projectWithItems struct {
	ID    string `json:"id"`
	Items *struct {
		PageInfo graphQLPageInfo       `json:"pageInfo"`
		Nodes    []*graphQLProjectItem `json:"nodes"`
	} `json:"items"`
}

type graphQLPageInfo struct {
	HasNextPage bool   `json:"hasNextPage"`
	EndCursor   string `json:"endCursor"`
}

type graphQLProjectItem struct {
	ID         string     `json:"id"`
	Type       string     `json:"type"`
	IsArchived bool       `json:"isArchived"`
	UpdatedAt  *time.Time `json:"updatedAt"`
	Content    *struct {
		TypeName   string `json:"__typename"`
		ID         string `json:"id"`
		Number     int    `json:"number"`
		URL        string `json:"url"`
		Title      string `json:"title"`
		State      string `json:"state"`
		Repository *struct {
			NameWithOwner string `json:"nameWithOwner"`
		} `json:"repository"`
	} `json:"content"`
	FieldValues *struct {
		PageInfo graphQLPageInfo             `json:"pageInfo"`
		Nodes    []*graphQLProjectFieldValue `json:"nodes"`
	} `json:"fieldValues"`
}

type graphQLProjectFieldValue struct {
	TypeName    string        `json:"__typename"`
	Text        string        `json:"text"`
	Number      *float64      `json:"number"`
	Date        string        `json:"date"`
	Name        string        `json:"name"`
	OptionID    string        `json:"optionId"`
	Title       string        `json:"title"`
	IterationID string        `json:"iterationId"`
	StartDate   string        `json:"startDate"`
	Field       *projectField `json:"field"`
}

// graphQLAnswerStatus classifies one GraphQL answer before an operation reads its data.
type graphQLAnswerStatus uint8

const (
	graphQLAnswerData graphQLAnswerStatus = iota + 1
	graphQLAnswerRetry
	graphQLAnswerRevoked
	graphQLAnswerForbidden
	graphQLAnswerNotFound
	graphQLAnswerRejected
	graphQLAnswerInvalid
)

// graphQLAnswer is one classified GraphQL answer; graphQLAnswerData means the destination was decoded.
type graphQLAnswer struct {
	status   graphQLAnswerStatus
	response providerResponse
	failure  sdkgo.Failure
	delay    time.Duration
}

// Definition returns the manifest-generated execution and branch contract.
func (AddProjectItemOperation) Definition() sdkgo.MutationDefinition {
	return AddProjectItemDefinition
}

// IdempotencyKey derives the key recorded in the Receipt from the stable Call ID. GitHub accepts no
// idempotency key; adding content that is already on the project returns the existing item instead.
func (AddProjectItemOperation) IdempotencyKey(callID sdkgo.CallID, _ AddProjectItemInput) sdkgo.IdempotencyKey {
	return sdkgo.IdempotencyKey(callID)
}

// Invoke reads the project ID and the content's node ID with one GraphQL query, then adds the content with
// one GraphQL mutation. Invalid input and a connection without the github-oauth-projects method select a
// branch before GitHub is called. Rate limits, 5xx answers, transport failures, and unusable answers return
// Retry, because adding the same content again returns the existing item.
func (operation AddProjectItemOperation) Invoke(call sdkgo.Call, input AddProjectItemInput) sdkgo.MutationAttempt[AddedProjectItem] {
	document, variables, failure := buildProjectContentLookup(input)
	if failure != nil {
		return sdkgo.NewMutationBranch(AddProjectItemBranchDefect, AddedProjectItem{}, failure, sdkgo.Receipt{})
	}
	credential, attempt := resolveProjectsCredential[AddedProjectItem](operation.client, call, addProjectItemOperationID, AddedProjectItem{},
		AddProjectItemBranchDefect, AddProjectItemBranchInsufficientScope)
	if attempt != nil {
		return *attempt
	}
	var lookup projectContentLookup
	answer := operation.client.postGraphQL(call, &credential, addProjectItemOperationID, document, variables, &lookup)
	if answer.status != graphQLAnswerData {
		return projectMutationAttempt(answer, AddedProjectItem{}, addProjectItemBranches())
	}
	content := lookup.Resource
	if document == projectContentByNodeIDDocument {
		content = lookup.Node
	}
	if lookup.RepositoryOwner == nil || lookup.RepositoryOwner.ProjectV2 == nil || lookup.RepositoryOwner.ProjectV2.ID == "" {
		return projectMutationBranch(AddProjectItemBranchNotFound, AddedProjectItem{}, addProjectItemOperationID, sdkgo.FailureNotFound,
			"GitHub project was not found", answer.response)
	}
	if content == nil || (content.TypeName != "Issue" && content.TypeName != "PullRequest") || content.ID == "" {
		return projectMutationBranch(AddProjectItemBranchNotFound, AddedProjectItem{}, addProjectItemOperationID, sdkgo.FailureNotFound,
			"GitHub issue or pull request was not found", answer.response)
	}
	projectID := lookup.RepositoryOwner.ProjectV2.ID
	var added addProjectItemPayload
	answer = operation.client.postGraphQL(call, &credential, addProjectItemOperationID, addProjectItemDocument,
		map[string]any{"projectId": projectID, "contentId": content.ID}, &added)
	if answer.status != graphQLAnswerData {
		return projectMutationAttempt(answer, AddedProjectItem{}, addProjectItemBranches())
	}
	if added.AddProjectV2ItemByID == nil || added.AddProjectV2ItemByID.Item == nil || !projectNodeIDPattern.MatchString(added.AddProjectV2ItemByID.Item.ID) {
		return sdkgo.NewMutationRetry[AddedProjectItem](providerFailure(addProjectItemOperationID, sdkgo.FailureProtocol, "GitHub returned an invalid project item"), 0)
	}
	output := AddedProjectItem{ProjectID: projectID, ItemID: added.AddProjectV2ItemByID.Item.ID, ContentNodeID: content.ID}
	addedReceipt := receipt(answer.response)
	addedReceipt.ProviderObjectID = output.ItemID
	return sdkgo.NewMutationBranch(AddProjectItemBranchAdded, output, nil, addedReceipt)
}

// Definition returns the manifest-generated execution and branch contract.
func (SetProjectItemFieldOperation) Definition() sdkgo.MutationDefinition {
	return SetProjectItemFieldDefinition
}

// IdempotencyKey derives the key recorded in the Receipt from the stable Call ID. GitHub accepts no
// idempotency key; setting an absolute value is safe to send again instead.
func (SetProjectItemFieldOperation) IdempotencyKey(callID sdkgo.CallID, _ SetProjectItemFieldInput) sdkgo.IdempotencyKey {
	return sdkgo.IdempotencyKey(callID)
}

// Invoke reads the project's fields and the item's project with one GraphQL query, resolves the field and
// any single select option by name, then sets or clears the value with one GraphQL mutation. An unknown
// field, an unknown option, and a value the field's kind does not accept select their branches before the
// mutation is sent. Unknown outcomes return Retry, because sending the same value again is harmless.
func (operation SetProjectItemFieldOperation) Invoke(call sdkgo.Call, input SetProjectItemFieldInput) sdkgo.MutationAttempt[UpdatedProjectItemField] {
	requested := UpdatedProjectItemField{ItemID: strings.TrimSpace(input.ItemID), FieldName: strings.TrimSpace(input.FieldName)}
	request, failure := buildProjectFieldUpdate(input)
	if failure != nil {
		return sdkgo.NewMutationBranch(SetProjectItemFieldBranchDefect, requested, failure, sdkgo.Receipt{})
	}
	credential, attempt := resolveProjectsCredential[UpdatedProjectItemField](operation.client, call, setProjectItemFieldOperationID, requested,
		SetProjectItemFieldBranchDefect, SetProjectItemFieldBranchInsufficientScope)
	if attempt != nil {
		return *attempt
	}
	var lookup projectFieldsLookup
	answer := operation.client.postGraphQL(call, &credential, setProjectItemFieldOperationID, projectFieldsDocument,
		map[string]any{"owner": request.owner, "number": request.projectNumber, "itemId": request.itemID}, &lookup)
	if answer.status != graphQLAnswerData {
		return projectMutationAttempt(answer, requested, setProjectItemFieldBranches())
	}
	if lookup.RepositoryOwner == nil || lookup.RepositoryOwner.ProjectV2 == nil || lookup.RepositoryOwner.ProjectV2.ID == "" {
		return projectMutationBranch(SetProjectItemFieldBranchNotFound, requested, setProjectItemFieldOperationID, sdkgo.FailureNotFound,
			"GitHub project was not found", answer.response)
	}
	project := lookup.RepositoryOwner.ProjectV2
	if lookup.Node == nil || lookup.Node.ID != request.itemID || lookup.Node.Project == nil || lookup.Node.Project.ID != project.ID {
		return projectMutationBranch(SetProjectItemFieldBranchNotFound, requested, setProjectItemFieldOperationID, sdkgo.FailureNotFound,
			"GitHub project item was not found in the project", answer.response)
	}
	if project.Fields == nil {
		return sdkgo.NewMutationRetry[UpdatedProjectItemField](providerFailure(setProjectItemFieldOperationID, sdkgo.FailureProtocol, "GitHub returned an invalid project field list"), 0)
	}
	field, isFound := findProjectField(project.Fields.Nodes, request.fieldName)
	if !isFound {
		return projectMutationBranch(SetProjectItemFieldBranchFieldNotFound, requested, setProjectItemFieldOperationID, sdkgo.FailureNotFound,
			"GitHub project has no field with the requested name", answer.response)
	}
	fieldKind := projectFieldKind(field.DataType)
	if !request.acceptsFieldKind(fieldKind) {
		return projectMutationBranch(SetProjectItemFieldBranchFieldTypeMismatch, requested, setProjectItemFieldOperationID, sdkgo.FailureValidation,
			"GitHub project field does not accept the requested value", answer.response)
	}
	output := requested
	output.ProjectID, output.FieldID, output.FieldKind, output.Cleared = project.ID, field.ID, fieldKind, request.isClear
	document, variables := clearProjectItemFieldDocument, map[string]any{"projectId": project.ID, "itemId": request.itemID, "fieldId": field.ID}
	if !request.isClear {
		value := request.value
		if request.kind == ProjectFieldKindSingleSelect {
			optionID, isOptionFound := findProjectSelectOption(field.Options, request.optionName)
			if !isOptionFound {
				return projectMutationBranch(SetProjectItemFieldBranchOptionNotFound, requested, setProjectItemFieldOperationID, sdkgo.FailureNotFound,
					"GitHub project field has no option with the requested name", answer.response)
			}
			value, output.SingleSelectOptionID = map[string]any{"singleSelectOptionId": optionID}, optionID
		}
		document = updateProjectItemFieldDocument
		variables["value"] = value
	}
	var updated projectItemFieldPayload
	answer = operation.client.postGraphQL(call, &credential, setProjectItemFieldOperationID, document, variables, &updated)
	if answer.status != graphQLAnswerData {
		return projectMutationAttempt(answer, requested, setProjectItemFieldBranches())
	}
	result := updated.UpdateProjectV2ItemFieldValue
	if request.isClear {
		result = updated.ClearProjectV2ItemFieldValue
	}
	if result == nil || result.ProjectV2Item == nil || result.ProjectV2Item.ID != request.itemID {
		return sdkgo.NewMutationRetry[UpdatedProjectItemField](providerFailure(setProjectItemFieldOperationID, sdkgo.FailureProtocol, "GitHub returned an invalid project item"), 0)
	}
	updatedReceipt := receipt(answer.response)
	updatedReceipt.ProviderObjectID = request.itemID
	return sdkgo.NewMutationBranch(SetProjectItemFieldBranchUpdated, output, nil, updatedReceipt)
}

// Definition returns the manifest-generated execution and branch contract.
func (ListProjectItemsOperation) Definition() sdkgo.QueryDefinition {
	return ListProjectItemsDefinition
}

// Invoke reads one page of project items with one GraphQL query. Invalid input and a connection without the
// github-oauth-projects method select a branch before GitHub is called.
func (operation ListProjectItemsOperation) Invoke(call sdkgo.Call, input ListProjectItemsInput) sdkgo.QueryAttempt[ProjectItemPage] {
	owner, projectNumber, failure := validateProject(listProjectItemsOperationID, input.Owner, input.ProjectNumber)
	pageSize := input.PageSize
	if pageSize == 0 {
		pageSize = defaultProjectItemPageSize
	}
	if failure == nil && (pageSize < 1 || pageSize > providerPageSize) {
		failure = projectValidationFailure(listProjectItemsOperationID, "page size must be 1 through 100")
	}
	if failure == nil && (len(input.Cursor) > maximumProjectCursorBytes || !isSingleLineText(input.Cursor)) {
		failure = projectValidationFailure(listProjectItemsOperationID, "project item cursor is invalid")
	}
	if failure != nil {
		return sdkgo.NewQueryBranch(ListProjectItemsBranchDefect, ProjectItemPage{}, failure, sdkgo.Receipt{})
	}
	credential, failure := operation.client.resolveCredential(call, listProjectItemsOperationID)
	if failure != nil {
		return sdkgo.NewQueryBranch(ListProjectItemsBranchDefect, ProjectItemPage{}, failure, sdkgo.Receipt{})
	}
	if credential.AuthMethodID != ProjectsAuthMethodID {
		scopeFailure := providerFailure(listProjectItemsOperationID, sdkgo.FailureAuthorization, "listProjectItems requires a connection authorized with the github-oauth-projects method")
		return sdkgo.NewQueryBranch(ListProjectItemsBranchInsufficientScope, ProjectItemPage{}, &scopeFailure, sdkgo.Receipt{})
	}
	variables := map[string]any{"owner": owner, "number": projectNumber, "first": pageSize}
	if input.Cursor != "" {
		variables["after"] = input.Cursor
	}
	var lookup projectItemsLookup
	answer := operation.client.postGraphQL(call, &credential, listProjectItemsOperationID, listProjectItemsDocument, variables, &lookup)
	switch answer.status {
	case graphQLAnswerData:
	case graphQLAnswerRetry:
		return sdkgo.NewQueryRetry[ProjectItemPage](answer.failure, answer.delay)
	default:
		return sdkgo.NewQueryBranch(listProjectItemsBranch(answer.status), ProjectItemPage{}, &answer.failure, receipt(answer.response))
	}
	if lookup.RepositoryOwner == nil || lookup.RepositoryOwner.ProjectV2 == nil || lookup.RepositoryOwner.ProjectV2.ID == "" {
		notFound := providerFailure(listProjectItemsOperationID, sdkgo.FailureNotFound, "GitHub project was not found")
		return sdkgo.NewQueryBranch(ListProjectItemsBranchNotFound, ProjectItemPage{}, &notFound, receipt(answer.response))
	}
	project := lookup.RepositoryOwner.ProjectV2
	page, isValid := projectItemPageFromGraphQL(project, pageSize, input.Cursor)
	if !isValid {
		invalid := providerFailure(listProjectItemsOperationID, sdkgo.FailureProtocol, "GitHub returned an invalid project item page")
		return sdkgo.NewQueryBranch(ListProjectItemsBranchInvalidResponse, ProjectItemPage{}, &invalid, receipt(answer.response))
	}
	return sdkgo.NewQueryBranch(ListProjectItemsBranchListed, page, nil, receipt(answer.response))
}

// postGraphQL sends one GraphQL request and decodes its data into destination. It checks the granted scopes
// against the github-oauth-projects method before reading errors or data.
func (client *Client) postGraphQL(call sdkgo.Call, credential *Credentials, operationID string, document string, variables map[string]any, destination any) graphQLAnswer {
	payload, err := json.Marshal(graphQLRequestBody{Query: document, Variables: variables})
	if err != nil {
		return graphQLAnswer{status: graphQLAnswerInvalid, failure: providerFailure(operationID, sdkgo.FailureLocalDefect, "GitHub GraphQL request could not be encoded")}
	}
	response, err := client.sendRequestToEndpointPath(call, credential, http.MethodPost, client.graphQLEndpointPath(), nil, payload)
	if err != nil {
		if errors.Is(err, errResponseTooLarge) {
			return graphQLAnswer{status: graphQLAnswerInvalid, response: response,
				failure: providerFailure(operationID, sdkgo.FailureResponseTooLarge, "GitHub response exceeds the configured size limit")}
		}
		return graphQLAnswer{status: graphQLAnswerRetry, failure: providerFailure(operationID, sdkgo.FailureTransport, "GitHub GraphQL request did not complete")}
	}
	if terminal := client.classify(operationID, response, responseBranches{}); terminal != nil {
		return graphQLStatusAnswer(operationID, response, *terminal)
	}
	if !hasExactGrantedScopes(response.header, githubProjectsOAuthScopes) {
		return graphQLAnswer{status: graphQLAnswerForbidden, response: response,
			failure: providerFailure(operationID, sdkgo.FailureAuthorization, "GitHub OAuth grant does not match the project and repo scopes")}
	}
	var envelope graphQLEnvelope
	if decodeJSON(response.body, &envelope) != nil {
		return graphQLAnswer{status: graphQLAnswerInvalid, response: response, failure: providerFailure(operationID, sdkgo.FailureProtocol, "GitHub returned an invalid GraphQL response")}
	}
	if len(envelope.Errors) > 0 {
		return client.graphQLErrorAnswer(operationID, response, envelope.Errors)
	}
	if len(envelope.Data) == 0 || string(envelope.Data) == "null" || json.Unmarshal(envelope.Data, destination) != nil {
		return graphQLAnswer{status: graphQLAnswerInvalid, response: response, failure: providerFailure(operationID, sdkgo.FailureProtocol, "GitHub returned an invalid GraphQL response")}
	}
	return graphQLAnswer{status: graphQLAnswerData, response: response}
}

// graphQLEndpointPath maps the REST base URL to GitHub's GraphQL endpoint: /graphql below the base path, or
// /api/graphql for a GitHub Enterprise Server /api/v3 base URL.
func (client *Client) graphQLEndpointPath() string {
	basePath := strings.TrimRight(client.baseURL.Path, "/")
	if strings.HasSuffix(basePath, enterpriseRESTPathSuffix) {
		return strings.TrimSuffix(basePath, enterpriseRESTPathSuffix) + enterpriseGraphQLEndpointSuffix
	}
	return basePath + graphQLEndpointSuffix
}

// graphQLStatusAnswer maps a non-2xx status. Only a definite refusal selects a branch; any other status is
// an unknown outcome that every Projects operation may repeat.
func graphQLStatusAnswer(operationID string, response providerResponse, terminal terminalResponse) graphQLAnswer {
	if terminal.isRetryable || !isDefiniteRefusalStatus(response.statusCode) {
		return graphQLAnswer{status: graphQLAnswerRetry, response: response, failure: terminal.failure, delay: terminal.delay}
	}
	switch response.statusCode {
	case http.StatusUnauthorized:
		return graphQLAnswer{status: graphQLAnswerRevoked, response: response, failure: terminal.failure}
	case http.StatusForbidden:
		return graphQLAnswer{status: graphQLAnswerForbidden, response: response, failure: terminal.failure}
	case http.StatusNotFound:
		return graphQLAnswer{status: graphQLAnswerNotFound, response: response, failure: terminal.failure}
	default:
		return graphQLAnswer{status: graphQLAnswerRejected, response: response,
			failure: providerFailure(operationID, statusFailureKind(response.statusCode), "GitHub rejected the GraphQL request")}
	}
}

// graphQLErrorAnswer classifies GitHub's GraphQL error types. A rate limit retries after GitHub's delay; an
// error without a documented type, such as an internal timeout, is an unknown outcome and retries.
func (client *Client) graphQLErrorAnswer(operationID string, response providerResponse, graphQLErrors []graphQLError) graphQLAnswer {
	hasType := func(types ...string) bool {
		for _, graphQLError := range graphQLErrors {
			for _, errorType := range types {
				if graphQLError.Type == errorType {
					return true
				}
			}
		}
		return false
	}
	hasValidationCode := false
	for _, graphQLError := range graphQLErrors {
		hasValidationCode = hasValidationCode || graphQLError.Type == "" && graphQLError.Extensions != nil && graphQLError.Extensions.Code != ""
	}
	switch {
	case hasType("RATE_LIMITED"):
		return graphQLAnswer{status: graphQLAnswerRetry, response: response, delay: retryDelay(response.header, client.now()),
			failure: providerFailure(operationID, sdkgo.FailureRateLimit, "GitHub rate limit was reached")}
	case hasType("INSUFFICIENT_SCOPES", "FORBIDDEN"):
		return graphQLAnswer{status: graphQLAnswerForbidden, response: response,
			failure: providerFailure(operationID, sdkgo.FailureAuthorization, "GitHub authorization is forbidden or lacks scope")}
	case hasType("NOT_FOUND"):
		return graphQLAnswer{status: graphQLAnswerNotFound, response: response,
			failure: providerFailure(operationID, sdkgo.FailureNotFound, "GitHub resource was not found")}
	case hasType("VALIDATION", "UNPROCESSABLE", "BAD_REQUEST", "ARGUMENT_ERROR") || hasValidationCode:
		return graphQLAnswer{status: graphQLAnswerRejected, response: response,
			failure: providerFailure(operationID, sdkgo.FailureValidation, "GitHub rejected the GraphQL request")}
	default:
		return graphQLAnswer{status: graphQLAnswerRetry, response: response,
			failure: providerFailure(operationID, sdkgo.FailureAvailability, "GitHub GraphQL request failed")}
	}
}

// projectMutationBranches names a Projects Mutation's branches for each answer status.
type projectMutationBranches struct {
	revoked          sdkgo.BranchID
	forbidden        sdkgo.BranchID
	notFound         sdkgo.BranchID
	providerRejected sdkgo.BranchID
}

// projectMutationAttempt maps a non-data answer. An invalid or oversized answer retries, because both
// Projects Mutations are safe to send again.
func projectMutationAttempt[T any](answer graphQLAnswer, requested T, branches projectMutationBranches) sdkgo.MutationAttempt[T] {
	branch := sdkgo.BranchID("")
	switch answer.status {
	case graphQLAnswerRevoked:
		branch = branches.revoked
	case graphQLAnswerForbidden:
		branch = branches.forbidden
	case graphQLAnswerNotFound:
		branch = branches.notFound
	case graphQLAnswerRejected:
		branch = branches.providerRejected
	default:
		return sdkgo.NewMutationRetry[T](answer.failure, answer.delay)
	}
	return sdkgo.NewMutationBranch(branch, requested, &answer.failure, receipt(answer.response))
}

func projectMutationBranch[T any](branch sdkgo.BranchID, requested T, operationID string, kind sdkgo.FailureKind, message string, response providerResponse) sdkgo.MutationAttempt[T] {
	failure := providerFailure(operationID, kind, message)
	return sdkgo.NewMutationBranch(branch, requested, &failure, receipt(response))
}

// resolveProjectsCredential returns Retry for a transient credential failure, defect for a terminal one, and
// insufficientScope for a connection without the github-oauth-projects method.
func resolveProjectsCredential[T any](client *Client, call sdkgo.Call, operationID string, requested T, defect sdkgo.BranchID, insufficientScope sdkgo.BranchID) (Credentials, *sdkgo.MutationAttempt[T]) {
	credential, failure, isTerminalCredential := client.resolveCredentialWithTerminality(call, operationID)
	var attempt sdkgo.MutationAttempt[T]
	switch {
	case failure != nil && !isTerminalCredential:
		attempt = sdkgo.NewMutationRetry[T](*failure, 0)
	case failure != nil:
		attempt = sdkgo.NewMutationBranch(defect, requested, failure, sdkgo.Receipt{})
	case credential.AuthMethodID != ProjectsAuthMethodID:
		scopeFailure := providerFailure(operationID, sdkgo.FailureAuthorization, operationID+" requires a connection authorized with the github-oauth-projects method")
		attempt = sdkgo.NewMutationBranch(insufficientScope, requested, &scopeFailure, sdkgo.Receipt{})
	default:
		return credential, nil
	}
	return Credentials{}, &attempt
}

func addProjectItemBranches() projectMutationBranches {
	return projectMutationBranches{
		revoked: AddProjectItemBranchAuthorizationRevoked, forbidden: AddProjectItemBranchInsufficientScope,
		notFound: AddProjectItemBranchNotFound, providerRejected: AddProjectItemBranchProviderRejected,
	}
}

func setProjectItemFieldBranches() projectMutationBranches {
	return projectMutationBranches{
		revoked: SetProjectItemFieldBranchAuthorizationRevoked, forbidden: SetProjectItemFieldBranchInsufficientScope,
		notFound: SetProjectItemFieldBranchNotFound, providerRejected: SetProjectItemFieldBranchProviderRejected,
	}
}

func listProjectItemsBranch(status graphQLAnswerStatus) sdkgo.BranchID {
	switch status {
	case graphQLAnswerRevoked:
		return ListProjectItemsBranchAuthorizationRevoked
	case graphQLAnswerForbidden:
		return ListProjectItemsBranchInsufficientScope
	case graphQLAnswerNotFound:
		return ListProjectItemsBranchNotFound
	case graphQLAnswerRejected:
		return ListProjectItemsBranchProviderRejected
	default:
		return ListProjectItemsBranchInvalidResponse
	}
}

// buildProjectContentLookup validates addProjectItem input and returns the lookup query and its variables.
func buildProjectContentLookup(input AddProjectItemInput) (string, map[string]any, *sdkgo.Failure) {
	owner, projectNumber, failure := validateProject(addProjectItemOperationID, input.Owner, input.ProjectNumber)
	if failure != nil {
		return "", nil, failure
	}
	contentURL, contentNodeID := strings.TrimSpace(input.ContentURL), strings.TrimSpace(input.ContentNodeID)
	switch {
	case (contentURL == "") == (contentNodeID == ""):
		return "", nil, projectValidationFailure(addProjectItemOperationID, "set exactly one of contentUrl and contentNodeId")
	case contentNodeID != "" && !projectNodeIDPattern.MatchString(contentNodeID):
		return "", nil, projectValidationFailure(addProjectItemOperationID, "GitHub content node ID is invalid")
	case contentNodeID != "":
		return projectContentByNodeIDDocument, map[string]any{"owner": owner, "number": projectNumber, "contentId": contentNodeID}, nil
	}
	parsed, err := url.Parse(contentURL)
	if err != nil || len(contentURL) > maximumProjectContentURLBytes || (parsed.Scheme != "https" && parsed.Scheme != "http") ||
		parsed.Hostname() == "" || parsed.User != nil || !isSingleLineText(contentURL) {
		return "", nil, projectValidationFailure(addProjectItemOperationID, "GitHub content URL must be an absolute issue or pull request URL")
	}
	return projectContentByURLDocument, map[string]any{"owner": owner, "number": projectNumber, "url": contentURL}, nil
}

// projectFieldUpdate is one validated setProjectItemField request.
type projectFieldUpdate struct {
	owner         string
	projectNumber int
	itemID        string
	fieldName     string
	kind          string
	value         map[string]any
	optionName    string
	isClear       bool
}

// acceptsFieldKind reports whether the field's kind takes the requested value. Clearing accepts every kind
// the connector reads; iteration fields can only be cleared.
func (update projectFieldUpdate) acceptsFieldKind(fieldKind string) bool {
	if update.isClear {
		return fieldKind != ""
	}
	return fieldKind == update.kind
}

func buildProjectFieldUpdate(input SetProjectItemFieldInput) (projectFieldUpdate, *sdkgo.Failure) {
	owner, projectNumber, failure := validateProject(setProjectItemFieldOperationID, input.Owner, input.ProjectNumber)
	if failure != nil {
		return projectFieldUpdate{}, failure
	}
	update := projectFieldUpdate{owner: owner, projectNumber: projectNumber, itemID: strings.TrimSpace(input.ItemID),
		fieldName: strings.TrimSpace(input.FieldName), optionName: strings.TrimSpace(input.SingleSelectOptionName), isClear: input.Clear}
	if !projectNodeIDPattern.MatchString(update.itemID) {
		return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project item ID is invalid")
	}
	if update.fieldName == "" || !isSingleLineText(update.fieldName) || utf8.RuneCountInString(update.fieldName) > maximumProjectFieldNameCharacters {
		return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project field name must be one line of 1 through 256 characters")
	}
	valueCount := 0
	for _, isSet := range []bool{input.Text != nil, input.Number != nil, input.Date != "", input.SingleSelectOptionName != "", input.Clear} {
		if isSet {
			valueCount++
		}
	}
	if valueCount != 1 {
		return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "set exactly one of text, number, date, singleSelectOptionName, and clear")
	}
	switch {
	case input.Text != nil:
		if !utf8.ValidString(*input.Text) || strings.ContainsRune(*input.Text, 0) || utf8.RuneCountInString(*input.Text) > maximumProjectTextValueCharacters {
			return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project text value must be valid text of at most 1024 characters")
		}
		update.kind, update.value = ProjectFieldKindText, map[string]any{"text": *input.Text}
	case input.Number != nil:
		if math.IsNaN(*input.Number) || math.IsInf(*input.Number, 0) {
			return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project number value must be finite")
		}
		update.kind, update.value = ProjectFieldKindNumber, map[string]any{"number": *input.Number}
	case input.Date != "":
		date := strings.TrimSpace(input.Date)
		if _, err := time.Parse(time.DateOnly, date); err != nil || !projectDatePattern.MatchString(date) {
			return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project date value must be a YYYY-MM-DD day")
		}
		update.kind, update.value = ProjectFieldKindDate, map[string]any{"date": date}
	case input.SingleSelectOptionName != "":
		if update.optionName == "" || !isSingleLineText(update.optionName) || utf8.RuneCountInString(update.optionName) > maximumProjectOptionNameCharacters {
			return projectFieldUpdate{}, projectValidationFailure(setProjectItemFieldOperationID, "GitHub project option name must be one line of 1 through 256 characters")
		}
		update.kind = ProjectFieldKindSingleSelect
	}
	return update, nil
}

// validateProject checks the owner login and the project number.
func validateProject(operationID string, owner string, projectNumber int) (string, int, *sdkgo.Failure) {
	owner = strings.TrimSpace(owner)
	if !githubLoginPattern.MatchString(owner) {
		return "", 0, projectValidationFailure(operationID, "GitHub project owner login is invalid")
	}
	if projectNumber < 1 || projectNumber > maximumProjectNumber {
		return "", 0, projectValidationFailure(operationID, "GitHub project number must be positive")
	}
	return owner, projectNumber, nil
}

func projectValidationFailure(operationID string, message string) *sdkgo.Failure {
	failure := providerFailure(operationID, sdkgo.FailureValidation, message)
	return &failure
}

// findProjectField matches the field name exactly; GitHub keeps field names unique within a project.
func findProjectField(fields []projectField, name string) (projectField, bool) {
	for _, field := range fields {
		if field.ID != "" && strings.TrimSpace(field.Name) == name {
			return field, true
		}
	}
	return projectField{}, false
}

func findProjectSelectOption(options []projectSelectOption, name string) (string, bool) {
	for _, option := range options {
		if option.ID != "" && strings.TrimSpace(option.Name) == name {
			return option.ID, true
		}
	}
	return "", false
}

// projectFieldKind maps GitHub's ProjectV2FieldType to a connector kind, or empty for a kind it cannot set.
func projectFieldKind(dataType string) string {
	switch dataType {
	case "TEXT":
		return ProjectFieldKindText
	case "NUMBER":
		return ProjectFieldKindNumber
	case "DATE":
		return ProjectFieldKindDate
	case "SINGLE_SELECT":
		return ProjectFieldKindSingleSelect
	case "ITERATION":
		return ProjectFieldKindIteration
	default:
		return ""
	}
}

// projectItemPageFromGraphQL bounds the page and reports false for a page that breaks GitHub's contract.
func projectItemPageFromGraphQL(project *projectWithItems, pageSize int, cursor string) (ProjectItemPage, bool) {
	if project.Items == nil || project.Items.Nodes == nil || len(project.Items.Nodes) > pageSize {
		return ProjectItemPage{}, false
	}
	page := ProjectItemPage{ProjectID: project.ID, Items: make([]ProjectItem, 0, len(project.Items.Nodes))}
	for _, node := range project.Items.Nodes {
		item, isValid := projectItemFromGraphQL(node)
		if !isValid {
			return ProjectItemPage{}, false
		}
		page.Items = append(page.Items, item)
	}
	if project.Items.PageInfo.HasNextPage {
		endCursor := project.Items.PageInfo.EndCursor
		if endCursor == "" || endCursor == cursor || len(endCursor) > maximumProjectCursorBytes || !isSingleLineText(endCursor) {
			return ProjectItemPage{}, false
		}
		page.NextCursor = endCursor
	}
	return page, true
}

func projectItemFromGraphQL(node *graphQLProjectItem) (ProjectItem, bool) {
	if node == nil || !projectNodeIDPattern.MatchString(node.ID) || node.UpdatedAt == nil || node.FieldValues == nil {
		return ProjectItem{}, false
	}
	item := ProjectItem{
		ItemID: node.ID, ContentType: projectItemContentType(node.Type), IsArchived: node.IsArchived, UpdatedAt: node.UpdatedAt.UTC(),
		FieldValues: make([]ProjectItemFieldValue, 0, len(node.FieldValues.Nodes)), FieldValuesTruncated: node.FieldValues.PageInfo.HasNextPage,
	}
	if item.ContentType == "" {
		return ProjectItem{}, false
	}
	if content := node.Content; content != nil {
		item.ContentNodeID, item.Number, item.URL = boundedString(content.ID, maximumNodeIDBytes), max(content.Number, 0), safeURL(content.URL)
		item.Title, item.State = boundedString(content.Title, maximumTitleBytes), strings.ToLower(boundedString(content.State, maximumIssueStateBytes))
		if content.Repository != nil {
			item.Repository = boundedString(content.Repository.NameWithOwner, maximumProjectRepositoryBytes)
		}
	}
	for _, value := range node.FieldValues.Nodes {
		if fieldValue, isKnown := projectItemFieldValueFromGraphQL(value); isKnown {
			item.FieldValues = append(item.FieldValues, fieldValue)
		}
	}
	return item, true
}

// projectItemFieldValueFromGraphQL keeps the value kinds the connector reads; others, such as labels, are
// left out.
func projectItemFieldValueFromGraphQL(value *graphQLProjectFieldValue) (ProjectItemFieldValue, bool) {
	if value == nil || value.Field == nil || value.Field.ID == "" {
		return ProjectItemFieldValue{}, false
	}
	fieldValue := ProjectItemFieldValue{FieldID: boundedString(value.Field.ID, maximumNodeIDBytes), FieldName: boundedString(value.Field.Name, maximumProjectValueBytes)}
	switch value.TypeName {
	case "ProjectV2ItemFieldTextValue":
		fieldValue.Kind, fieldValue.Text = ProjectFieldKindText, boundedString(value.Text, maximumProjectValueBytes)
	case "ProjectV2ItemFieldNumberValue":
		fieldValue.Kind, fieldValue.Number = ProjectFieldKindNumber, value.Number
	case "ProjectV2ItemFieldDateValue":
		fieldValue.Kind, fieldValue.Date = ProjectFieldKindDate, boundedString(value.Date, maximumIssueStateBytes)
	case "ProjectV2ItemFieldSingleSelectValue":
		fieldValue.Kind = ProjectFieldKindSingleSelect
		fieldValue.SingleSelectOptionName = boundedString(value.Name, maximumProjectValueBytes)
		fieldValue.SingleSelectOptionID = boundedString(value.OptionID, maximumNodeIDBytes)
	case "ProjectV2ItemFieldIterationValue":
		fieldValue.Kind = ProjectFieldKindIteration
		fieldValue.IterationTitle = boundedString(value.Title, maximumProjectValueBytes)
		fieldValue.IterationID = boundedString(value.IterationID, maximumNodeIDBytes)
		fieldValue.IterationStartDate = boundedString(value.StartDate, maximumIssueStateBytes)
	default:
		return ProjectItemFieldValue{}, false
	}
	return fieldValue, true
}

func projectItemContentType(itemType string) string {
	switch itemType {
	case "ISSUE":
		return ProjectItemContentTypeIssue
	case "PULL_REQUEST":
		return ProjectItemContentTypePullRequest
	case "DRAFT_ISSUE":
		return ProjectItemContentTypeDraftIssue
	case "REDACTED":
		return ProjectItemContentTypeRedacted
	default:
		// A content type GitHub adds later stays readable.
		return strings.ToLower(boundedString(itemType, maximumIssueStateBytes))
	}
}
