// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package projectitems

import (
	"testing"

	"github.com/superdurable/dex-connectors-library/connectors/github/go"
	"github.com/superdurable/dex/sdk-go/dex"
)

// TestRegisteredTypesMatchTheFlowDefinitionGraph guards Dex Web Start Flow, which starts the graph's
// unqualified Flow and start Step names.
func TestRegisteredTypesMatchTheFlowDefinitionGraph(t *testing.T) {
	if flowType := dex.GetFinalFlowType(&Flow{}); flowType != "GitHubProjectItems" {
		t.Fatalf("Flow type = %q", flowType)
	}
	for got, want := range map[string]string{
		dex.GetFinalStepType[Input](startProjectItem{}):                             "startProjectItem",
		dex.GetFinalStepType[github.AddProjectItemResult](recordAddedItem{}):        "recordAddedItem",
		dex.GetFinalStepType[github.SetProjectItemFieldResult](recordFieldUpdate{}): "recordFieldUpdate",
		dex.GetFinalStepType[github.ListProjectItemsResult](recordProjectItems{}):   "recordProjectItems",
	} {
		if got != want {
			t.Fatalf("Step type = %q, want %q", got, want)
		}
	}
}

func TestFieldUpdateInputMapsTheNextUnrecordedUpdate(t *testing.T) {
	text := "Needs a design review"
	report := Report{
		Input: Input{Owner: "octo-org", ProjectNumber: 7, FieldUpdates: []FieldUpdate{
			{FieldName: "Status", SingleSelectOptionName: "In progress"}, {FieldName: "Notes", Text: &text},
		}},
		AddedItem:     &github.AddedProjectItem{ItemID: "PVTI_item"},
		UpdatedFields: []github.UpdatedProjectItemField{{ItemID: "PVTI_item", FieldName: "Status"}},
	}
	input := fieldUpdateInput(report)
	if input.Owner != "octo-org" || input.ProjectNumber != 7 || input.ItemID != "PVTI_item" || input.FieldName != "Notes" || input.Text != &text {
		t.Fatalf("input = %+v", input)
	}
}

func TestFindProjectItemMatchesTheItemID(t *testing.T) {
	items := []github.ProjectItem{{ItemID: "PVTI_other"}, {ItemID: "PVTI_item", Title: "Crash"}}
	item, isListed := findProjectItem(items, "PVTI_item")
	if !isListed || item.Title != "Crash" {
		t.Fatalf("found %+v, listed %v", item, isListed)
	}
	if _, isListed := findProjectItem(items, "PVTI_missing"); isListed {
		t.Fatal("a missing item was found")
	}
}
