// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package createproject

import (
	"errors"

	"github.com/superdurable/dex-connectors-library/connectors/sentry/go"
	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex/sdk-go/dex"
)

// DeleteFlowType is the stable project deletion example identity.
const DeleteFlowType = "SentryDeleteProject"

var deletedProjectAttribute = dex.DefineAttribute[sentry.DeletedProject]("sentry-deleted-project")

// DeleteFlow schedules project deletion and returns the deleted slug.
type DeleteFlow struct {
	dex.FlowDefaults
	connection sentry.Connection
}

// NewDeleteFlow binds the project deletion example to the named connection.
func NewDeleteFlow(connection sentry.Connection) *DeleteFlow {
	return &DeleteFlow{connection: connection}
}

// GetFlowType returns the stable project deletion example identity.
func (*DeleteFlow) GetFlowType() string { return DeleteFlowType }

// GetPersistenceSchema registers the deleted project receipt.
func (*DeleteFlow) GetPersistenceSchema() dex.PersistenceSchema {
	return dex.PersistenceSchema{Attributes: []dex.AttributeDef{deletedProjectAttribute}}
}

// GetRPCs exposes the deletion result in Dex Web.
func (flow *DeleteFlow) GetRPCs() []dex.RPCDef {
	return []dex.RPCDef{dex.DefineRPC(flow.GetDexSummary, nil), dex.DefineRPC(flow.GetDexDisplay, nil)}
}

// GetDexSummary returns the accepted deletion.
// dex:field attribute-key:sentry-deleted-project value-type:json editable:false description:"Accepted deletion"
func (*DeleteFlow) GetDexSummary(ctx dex.Context, _ dex.None) (*dex.RPCResult[map[string]any], error) {
	value, err := readDeletedProject(ctx)
	if err != nil {
		return nil, err
	}
	return &dex.RPCResult[map[string]any]{Output: map[string]any{"sentry-deleted-project": value}}, nil
}

// GetDexDisplay returns the accepted deletion.
// dex:field attribute-key:sentry-deleted-project value-type:json editable:false description:"Accepted deletion"
func (*DeleteFlow) GetDexDisplay(ctx dex.Context, _ dex.None) (*dex.RPCResult[map[string]any], error) {
	value, err := readDeletedProject(ctx)
	if err != nil {
		return nil, err
	}
	return &dex.RPCResult[map[string]any]{Output: map[string]any{"sentry-deleted-project": value}}, nil
}

// GetSteps registers the deletion and its completion Steps.
func (flow *DeleteFlow) GetSteps() []dex.StepDef {
	return []dex.StepDef{
		dex.DefineStartStep(sentry.NewDeleteProjectStep(sentry.DeleteProjectStepConfig[sentry.DeleteProjectInput]{
			StepType: "DeleteSentryProject", ConnectionName: ConnectionName, Connection: flow.connection,
			Annotations: sdkgo.StepAnnotations{
				GroupID: "sentry-project", GroupLabel: "Sentry project",
				Explanation: "Ask Sentry to schedule deletion of the selected project.",
			},
			MapToOperationInput: func(request sentry.DeleteProjectInput) sentry.DeleteProjectInput { return request },
			Deleted:             sdkgo.GoTo(completeDeletion{}),
		})),
		dex.DefineStep(completeDeletion{}),
	}
}

// dex:group group-id:sentry-project group-label:"Sentry project"
// dex:explanation text:"Complete with the slug Sentry accepted for deletion."
type completeDeletion struct {
	dex.StepDefaultsNoWaitFor[sentry.DeleteProjectResult]
}

func (completeDeletion) GetStepType() string { return "CompleteSentryProjectDeletion" }

func (completeDeletion) Execute(ctx dex.Context, result sentry.DeleteProjectResult) (*dex.StepDecision, error) {
	if err := deletedProjectAttribute.Set(ctx, result.Value); err != nil {
		return nil, err
	}
	return dex.GracefulComplete(result.Value), nil
}

func readDeletedProject(ctx dex.Context) (sentry.DeletedProject, error) {
	value, err := deletedProjectAttribute.Get(ctx)
	var missing *dex.AttributeNotFoundError
	if errors.As(err, &missing) {
		return sentry.DeletedProject{}, nil
	}
	return value, err
}
