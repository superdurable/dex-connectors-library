// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

// Package projectitems demonstrates the GitHub addProjectItem, setProjectItemField, and listProjectItems
// operations.
package projectitems

import (
	"errors"
	"strings"

	"github.com/superdurable/dex-connectors-library/connectors/github/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/sdk-go/dex"
)

const (
	// FlowType is the stable Flow type shared by Dex Web Start Flow, the Worker registry, and open runs.
	FlowType = "GitHubProjectItems"
	// ConnectionName names the connection; it must use the github-oauth-projects method.
	ConnectionName           = "github-project-items"
	addProjectItemStepType   = "AddProjectItem"
	setItemFieldStepType     = "SetItemField"
	listProjectItemsStepType = "ListProjectItems"
	// Application Step types match the Flow Definition Graph so Dex Web starts and displays the same Steps.
	startProjectItemStepType   = "startProjectItem"
	recordAddedItemStepType    = "recordAddedItem"
	recordFieldUpdateStepType  = "recordFieldUpdate"
	recordProjectItemsStepType = "recordProjectItems"
	// ProjectItemPageSize is the number of project items read per page.
	ProjectItemPageSize = 50
	// MaxProjectItemPages bounds the pages read to find the added item's values.
	MaxProjectItemPages = 3
	// MaxFieldUpdates bounds the field updates one run makes.
	MaxFieldUpdates = 10
)

var reportAttribute = dex.DefineAttribute[Report]("github-project-items-report")

// Status is the stage of one project item run.
type Status string

const (
	StatusAddingItem    Status = "addingItem"
	StatusSettingFields Status = "settingFields"
	StatusReadingItems  Status = "readingItems"
	StatusCompleted     Status = "completed"
	StatusItemNotListed Status = "itemNotListed"
)

// Input names the project, the issue or pull request to add, and the field values to set on its item.
type Input struct {
	// Owner is the login of the user or organization that owns the project.
	Owner string `json:"owner"`
	// ProjectNumber is the number in the project's URL.
	ProjectNumber int `json:"projectNumber"`
	// ContentURL is the issue or pull request web URL.
	ContentURL string `json:"contentUrl"`
	// FieldUpdates are set in order on the added item; each sets exactly one value or clears the field.
	FieldUpdates []FieldUpdate `json:"fieldUpdates,omitempty"`
}

// FieldUpdate is one requested field value, named by field name.
type FieldUpdate struct {
	FieldName              string   `json:"fieldName"`
	Text                   *string  `json:"text,omitempty"`
	Number                 *float64 `json:"number,omitempty"`
	Date                   string   `json:"date,omitempty"`
	SingleSelectOptionName string   `json:"singleSelectOptionName,omitempty"`
	Clear                  bool     `json:"clear,omitempty"`
}

// ProjectItemPageRequest is the durable input of one project item page read.
type ProjectItemPageRequest struct {
	Owner         string `json:"owner"`
	ProjectNumber int    `json:"projectNumber"`
	Cursor        string `json:"cursor,omitempty"`
}

// Report is the durable record of one run that the Flow returns.
type Report struct {
	Input         Input                            `json:"input"`
	Status        Status                           `json:"status"`
	AddedItem     *github.AddedProjectItem         `json:"addedItem,omitempty"`
	UpdatedFields []github.UpdatedProjectItemField `json:"updatedFields,omitempty"`
	ItemPagesRead int                              `json:"itemPagesRead"`
	// Item is the added item as the project lists it, with every field value, including values edited by hand.
	Item *github.ProjectItem `json:"item,omitempty"`
}

type Flow struct {
	dex.FlowDefaults
	connection github.Connection
}

func NewFlow(connection github.Connection) *Flow {
	return &Flow{connection: connection}
}

// GetFlowType overrides the SDK's package-qualified default so that Dex Web starts the type this Worker
// registers.
func (*Flow) GetFlowType() string {
	return FlowType
}

func (flow *Flow) GetSteps() []dex.StepDef {
	return []dex.StepDef{
		dex.DefineStartStep(startProjectItem{}),
		dex.DefineStep(github.NewAddProjectItemStep(github.AddProjectItemStepConfig[Input]{
			StepType: addProjectItemStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "item-addition", GroupLabel: "Item addition", Explanation: "Add the issue or pull request to the project; a repeat returns the existing item."},
			Connection:  flow.connection,
			MapToOperationInput: func(input Input) github.AddProjectItemInput {
				return github.AddProjectItemInput{Owner: input.Owner, ProjectNumber: input.ProjectNumber, ContentURL: input.ContentURL}
			},
			Added: sdkgo.GoTo(recordAddedItem{}),
		})),
		dex.DefineStep(recordAddedItem{}),
		dex.DefineStep(github.NewSetProjectItemFieldStep(github.SetProjectItemFieldStepConfig[github.SetProjectItemFieldInput]{
			StepType: setItemFieldStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "field-updates", GroupLabel: "Field updates", Explanation: "Set one field of the added item by field name; a repeat sends the same value again."},
			Connection:  flow.connection,
			MapToOperationInput: func(input github.SetProjectItemFieldInput) github.SetProjectItemFieldInput {
				return input
			},
			Updated: sdkgo.GoTo(recordFieldUpdate{}),
		})),
		dex.DefineStep(recordFieldUpdate{}),
		dex.DefineStep(github.NewListProjectItemsStep(github.ListProjectItemsStepConfig[ProjectItemPageRequest]{
			StepType: listProjectItemsStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "item-read-back", GroupLabel: "Item read-back", Explanation: "List one page of project items to read the added item's field values."},
			Connection:  flow.connection,
			MapToOperationInput: func(request ProjectItemPageRequest) github.ListProjectItemsInput {
				return github.ListProjectItemsInput{
					Owner: request.Owner, ProjectNumber: request.ProjectNumber, PageSize: ProjectItemPageSize, Cursor: request.Cursor,
				}
			},
			Listed: sdkgo.GoTo(recordProjectItems{}),
		})),
		dex.DefineStep(recordProjectItems{}),
	}
}

func (flow *Flow) GetRPCs() []dex.RPCDef {
	return []dex.RPCDef{
		dex.DefineRPC(flow.GetDexSummary, nil),
		dex.DefineRPC(flow.GetDexDisplay, nil),
	}
}

func (*Flow) GetPersistenceSchema() dex.PersistenceSchema {
	return dex.PersistenceSchema{Attributes: []dex.AttributeDef{reportAttribute}}
}

// dex:field attribute-key:github-project-items-report value-type:json editable:false description:"GitHub project item status"
func (*Flow) GetDexSummary(ctx dex.Context, _ dex.None) (*dex.RPCResult[map[string]any], error) {
	report, err := optionalReport(ctx)
	if err != nil {
		return nil, err
	}
	return &dex.RPCResult[map[string]any]{Output: map[string]any{"github-project-items-report": report}}, nil
}

// dex:field attribute-key:github-project-items-report value-type:json editable:false description:"GitHub project item report"
func (*Flow) GetDexDisplay(ctx dex.Context, _ dex.None) (*dex.RPCResult[map[string]any], error) {
	report, err := optionalReport(ctx)
	if err != nil {
		return nil, err
	}
	return &dex.RPCResult[map[string]any]{Output: map[string]any{"github-project-items-report": report}}, nil
}

// optionalReport returns an empty report before the start Step records one.
func optionalReport(ctx dex.Context) (Report, error) {
	report, err := reportAttribute.Get(ctx)
	var missingAttribute *dex.AttributeNotFoundError
	if errors.As(err, &missingAttribute) {
		return Report{}, nil
	}
	return report, err
}

// dex:group group-id:request group-label:"Request"
// dex:explanation text:"Record the requested item and field values before adding the item."
type startProjectItem struct {
	dex.StepDefaults
}

func (startProjectItem) GetStepType() string { return startProjectItemStepType }

// WaitFor skips at once; Dex Web Start Flow calls it, and execute-only start Steps reject that.
func (startProjectItem) WaitFor(dex.Context, Input) (*dex.Wait, error) {
	return dex.SkipWaitImmediately(), nil
}

func (startProjectItem) Execute(ctx dex.Context, input Input) (*dex.StepDecision, error) {
	if len(input.FieldUpdates) > MaxFieldUpdates {
		return dex.ForceFail("fieldUpdates holds more than 10 updates"), nil
	}
	if err := reportAttribute.Set(ctx, Report{Input: input, Status: StatusAddingItem}); err != nil {
		return nil, err
	}
	return dex.GoTo(sdkgo.StepRef[Input](addProjectItemStepType), input), nil
}

// dex:group group-id:item-addition group-label:"Item addition"
// dex:explanation text:"Record the added item, then set the first requested field or read the item back."
type recordAddedItem struct {
	dex.StepDefaultsNoWaitFor[github.AddProjectItemResult]
}

func (recordAddedItem) GetStepType() string { return recordAddedItemStepType }

func (recordAddedItem) Execute(ctx dex.Context, result github.AddProjectItemResult) (*dex.StepDecision, error) {
	report, err := reportAttribute.Get(ctx)
	if err != nil {
		return nil, err
	}
	added := result.Value
	report.AddedItem = &added
	if hasPendingFieldUpdate(report) {
		report.Status = StatusSettingFields
		if err := reportAttribute.Set(ctx, report); err != nil {
			return nil, err
		}
		return dex.GoTo(sdkgo.StepRef[github.SetProjectItemFieldInput](setItemFieldStepType), fieldUpdateInput(report)), nil
	}
	report.Status = StatusReadingItems
	if err := reportAttribute.Set(ctx, report); err != nil {
		return nil, err
	}
	return dex.GoTo(sdkgo.StepRef[ProjectItemPageRequest](listProjectItemsStepType), projectItemPageRequest(report.Input, "")), nil
}

// dex:group group-id:field-updates group-label:"Field updates"
// dex:explanation text:"Record the updated field, then set the next requested field or read the item back."
type recordFieldUpdate struct {
	dex.StepDefaultsNoWaitFor[github.SetProjectItemFieldResult]
}

func (recordFieldUpdate) GetStepType() string { return recordFieldUpdateStepType }

func (recordFieldUpdate) Execute(ctx dex.Context, result github.SetProjectItemFieldResult) (*dex.StepDecision, error) {
	report, err := reportAttribute.Get(ctx)
	if err != nil {
		return nil, err
	}
	report.UpdatedFields = append(report.UpdatedFields, result.Value)
	if hasPendingFieldUpdate(report) {
		report.Status = StatusSettingFields
		if err := reportAttribute.Set(ctx, report); err != nil {
			return nil, err
		}
		return dex.GoTo(sdkgo.StepRef[github.SetProjectItemFieldInput](setItemFieldStepType), fieldUpdateInput(report)), nil
	}
	report.Status = StatusReadingItems
	if err := reportAttribute.Set(ctx, report); err != nil {
		return nil, err
	}
	return dex.GoTo(sdkgo.StepRef[ProjectItemPageRequest](listProjectItemsStepType), projectItemPageRequest(report.Input, "")), nil
}

// dex:group group-id:item-read-back group-label:"Item read-back"
// dex:explanation text:"Complete with the added item's values, or read the next page until the page budget runs out."
type recordProjectItems struct {
	dex.StepDefaultsNoWaitFor[github.ListProjectItemsResult]
}

func (recordProjectItems) GetStepType() string { return recordProjectItemsStepType }

func (recordProjectItems) Execute(ctx dex.Context, result github.ListProjectItemsResult) (*dex.StepDecision, error) {
	report, err := reportAttribute.Get(ctx)
	if err != nil {
		return nil, err
	}
	report.ItemPagesRead++
	if item, isListed := findProjectItem(result.Value.Items, report.AddedItem.ItemID); isListed {
		report.Item, report.Status = &item, StatusCompleted
		if err := reportAttribute.Set(ctx, report); err != nil {
			return nil, err
		}
		return dex.GracefulComplete(report), nil
	}
	if result.Value.NextCursor != "" && report.ItemPagesRead < MaxProjectItemPages {
		if err := reportAttribute.Set(ctx, report); err != nil {
			return nil, err
		}
		return dex.GoTo(sdkgo.StepRef[ProjectItemPageRequest](listProjectItemsStepType), projectItemPageRequest(report.Input, result.Value.NextCursor)), nil
	}
	report.Status = StatusItemNotListed
	if err := reportAttribute.Set(ctx, report); err != nil {
		return nil, err
	}
	return dex.GracefulComplete(report), nil
}

// hasPendingFieldUpdate reports a requested field update without a recorded result.
func hasPendingFieldUpdate(report Report) bool {
	return len(report.UpdatedFields) < len(report.Input.FieldUpdates)
}

// fieldUpdateInput maps the first requested update that has no recorded result.
func fieldUpdateInput(report Report) github.SetProjectItemFieldInput {
	update := report.Input.FieldUpdates[len(report.UpdatedFields)]
	return github.SetProjectItemFieldInput{
		Owner: report.Input.Owner, ProjectNumber: report.Input.ProjectNumber, ItemID: report.AddedItem.ItemID,
		FieldName: update.FieldName, Text: update.Text, Number: update.Number, Date: update.Date,
		SingleSelectOptionName: update.SingleSelectOptionName, Clear: update.Clear,
	}
}

func projectItemPageRequest(input Input, cursor string) ProjectItemPageRequest {
	return ProjectItemPageRequest{Owner: input.Owner, ProjectNumber: input.ProjectNumber, Cursor: cursor}
}

func findProjectItem(items []github.ProjectItem, itemID string) (github.ProjectItem, bool) {
	for _, item := range items {
		if strings.TrimSpace(item.ItemID) == itemID {
			return item, true
		}
	}
	return github.ProjectItem{}, false
}

var _ dex.Flow = (*Flow)(nil)
var _ dex.RPC[dex.None, map[string]any] = (*Flow)(nil).GetDexSummary
var _ dex.RPC[dex.None, map[string]any] = (*Flow)(nil).GetDexDisplay
