// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package adyen

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/require"
	"github.com/superdurable/dex-connectors-library/sdkgo"
)

const conformanceEndpointPath = "/v72"
const conformanceFixturePathPrefix = "/v72"

type conformanceAttemptContext struct {
	queryContext
	attempt int32
}

func (context *conformanceAttemptContext) Attempt() int32 { return context.attempt }

func newConformanceInvoker(t *testing.T, scenario conformanceScenario, endpoint string, transport *http.Client) conformanceInvoker {
	t.Helper()
	reference := sdkgo.ConnectionRef{Provider: "adyen", Name: "adyen"}
	client, err := New(Config{BaseURL: endpoint}, sdkgo.StaticCredentialProvider[Credentials]{
		reference: {APIKey: sdkgo.NewSecretString("sample-adyen-api-key")},
	}, WithHTTPClient(transport))
	require.NoError(t, err)
	context := &conformanceAttemptContext{attempt: 1}
	return &conformanceMappedInvoker{t: t, scenario: scenario, before: func(attempt int) {
		context.attempt = int32(attempt)
	}, actions: map[string]conformanceOperationInvocation{
		"lookupCardBrandsByBIN":  newConformanceQueryInvocation(t, scenario.Input, context, client.LookupCardBrandsByBIN(), reference),
		"capturePayment":         newConformanceMutationInvocation(t, scenario.Input, context, client.CapturePayment(), reference, scenario.CallID),
		"cancelPayment":          newConformanceMutationInvocation(t, scenario.Input, context, client.CancelPayment(), reference, scenario.CallID),
		"refundPayment":          newConformanceMutationInvocation(t, scenario.Input, context, client.RefundPayment(), reference, scenario.CallID),
		"reversePayment":         newConformanceMutationInvocation(t, scenario.Input, context, client.ReversePayment(), reference, scenario.CallID),
		"updateAuthorisedAmount": newConformanceMutationInvocation(t, scenario.Input, context, client.UpdateAuthorisedAmount(), reference, scenario.CallID),
		"listPaymentMethods":     newConformanceQueryInvocation(t, scenario.Input, context, client.ListPaymentMethods(), reference),
		"createPaymentLink":      newConformanceMutationInvocation(t, scenario.Input, context, client.CreatePaymentLink(), reference, scenario.CallID),
		"expirePaymentLink":      newConformanceMutationInvocation(t, scenario.Input, context, client.ExpirePaymentLink(), reference, scenario.CallID),
		"getPaymentLink":         newConformanceQueryInvocation(t, scenario.Input, context, client.GetPaymentLink(), reference),
	}}
}
