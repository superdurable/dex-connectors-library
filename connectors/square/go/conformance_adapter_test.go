// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package square

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = ""
const conformanceFixturePathPrefix = ""

type conformanceAttemptContext struct {
	queryContext
	attempt int32
}

func (context *conformanceAttemptContext) Attempt() int32 { return context.attempt }

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	connection := sdkgo.ConnectionRef{Provider: "square", Name: "square"}
	credentials := Credentials{AccessToken: sdkgo.NewSecretString("test-token")}
	if scenario.Name == "listPayments-defect" || scenario.Name == "listRefunds-defect" || scenario.Name == "listCustomers-defect" || scenario.Name == "listCatalogObjects-defect" || scenario.Name == "listLocations-defect" {
		credentials = Credentials{}
	}
	client, err := New(Config{BaseURL: endpoint}, sdkgo.StaticCredentialProvider[Credentials]{connection: credentials}, WithHTTPClient(transport))
	require.NoError(t, err)
	context := &conformanceAttemptContext{attempt: 1}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		context.attempt = int32(attempt)
	}, actions: map[string]conformanceOperationInvocation{
		"listPayments":              newConformanceQueryInvocation(t, scenario.Input, context, client.ListPayments(), connection),
		"getPayment":                newConformanceQueryInvocation(t, scenario.Input, context, client.GetPayment(), connection),
		"createPayment":             newConformanceMutationInvocation(t, scenario.Input, context, client.CreatePayment(), connection, scenario.CallID),
		"updatePayment":             newConformanceMutationInvocation(t, scenario.Input, context, client.UpdatePayment(), connection, scenario.CallID),
		"cancelPayment":             newConformanceMutationInvocation(t, scenario.Input, context, client.CancelPayment(), connection, scenario.CallID),
		"completePayment":           newConformanceMutationInvocation(t, scenario.Input, context, client.CompletePayment(), connection, scenario.CallID),
		"listRefunds":               newConformanceQueryInvocation(t, scenario.Input, context, client.ListRefunds(), connection),
		"getRefund":                 newConformanceQueryInvocation(t, scenario.Input, context, client.GetRefund(), connection),
		"refundPayment":             newConformanceMutationInvocation(t, scenario.Input, context, client.RefundPayment(), connection, scenario.CallID),
		"listCustomers":             newConformanceQueryInvocation(t, scenario.Input, context, client.ListCustomers(), connection),
		"searchCustomers":           newConformanceQueryInvocation(t, scenario.Input, context, client.SearchCustomers(), connection),
		"getCustomer":               newConformanceQueryInvocation(t, scenario.Input, context, client.GetCustomer(), connection),
		"createCustomer":            newConformanceMutationInvocation(t, scenario.Input, context, client.CreateCustomer(), connection, scenario.CallID),
		"updateCustomer":            newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateCustomer(), connection, scenario.CallID),
		"deleteCustomer":            newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteCustomer(), connection, scenario.CallID),
		"searchOrders":              newConformanceQueryInvocation(t, scenario.Input, context, client.SearchOrders(), connection),
		"getOrder":                  newConformanceQueryInvocation(t, scenario.Input, context, client.GetOrder(), connection),
		"createOrder":               newConformanceMutationInvocation(t, scenario.Input, context, client.CreateOrder(), connection, scenario.CallID),
		"updateOrder":               newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateOrder(), connection, scenario.CallID),
		"listCatalogObjects":        newConformanceQueryInvocation(t, scenario.Input, context, client.ListCatalogObjects(), connection),
		"searchCatalogObjects":      newConformanceQueryInvocation(t, scenario.Input, context, client.SearchCatalogObjects(), connection),
		"getCatalogObject":          newConformanceQueryInvocation(t, scenario.Input, context, client.GetCatalogObject(), connection),
		"upsertCatalogObject":       newConformanceMutationInvocation(t, scenario.Input, context, client.UpsertCatalogObject(), connection, scenario.CallID),
		"deleteCatalogObject":       newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteCatalogObject(), connection, scenario.CallID),
		"retrieveInventoryCount":    newConformanceQueryInvocation(t, scenario.Input, context, client.RetrieveInventoryCount(), connection),
		"setInventoryPhysicalCount": newConformanceMutationInvocation(t, scenario.Input, context, client.SetInventoryPhysicalCount(), connection, scenario.CallID),
		"listInvoices":              newConformanceQueryInvocation(t, scenario.Input, context, client.ListInvoices(), connection),
		"getInvoice":                newConformanceQueryInvocation(t, scenario.Input, context, client.GetInvoice(), connection),
		"createInvoice":             newConformanceMutationInvocation(t, scenario.Input, context, client.CreateInvoice(), connection, scenario.CallID),
		"updateInvoice":             newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateInvoice(), connection, scenario.CallID),
		"publishInvoice":            newConformanceMutationInvocation(t, scenario.Input, context, client.PublishInvoice(), connection, scenario.CallID),
		"cancelInvoice":             newConformanceMutationInvocation(t, scenario.Input, context, client.CancelInvoice(), connection, scenario.CallID),
		"deleteInvoice":             newConformanceMutationInvocation(t, scenario.Input, context, client.DeleteInvoice(), connection, scenario.CallID),
		"listLocations":             newConformanceQueryInvocation(t, scenario.Input, context, client.ListLocations(), connection),
		"getLocation":               newConformanceQueryInvocation(t, scenario.Input, context, client.GetLocation(), connection),
	}}
}
