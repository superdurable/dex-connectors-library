# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Operation-specific Amazon SES Step factory."""

from ._generated.steps import (
    new_create_custom_verification_email_template_step as new_create_custom_verification_email_template_step,
)
from ._generated.steps import new_create_email_identity_step as new_create_email_identity_step
from ._generated.steps import new_create_email_template_step as new_create_email_template_step
from ._generated.steps import (
    new_delete_custom_verification_email_template_step as new_delete_custom_verification_email_template_step,
)
from ._generated.steps import new_delete_email_identity_step as new_delete_email_identity_step
from ._generated.steps import new_delete_email_template_step as new_delete_email_template_step
from ._generated.steps import (
    new_get_custom_verification_email_template_step as new_get_custom_verification_email_template_step,
)
from ._generated.steps import new_get_email_identity_step as new_get_email_identity_step
from ._generated.steps import new_get_email_template_step as new_get_email_template_step
from ._generated.steps import (
    new_list_custom_verification_email_templates_step as new_list_custom_verification_email_templates_step,
)
from ._generated.steps import new_list_email_identities_step as new_list_email_identities_step
from ._generated.steps import new_list_email_templates_step as new_list_email_templates_step
from ._generated.steps import (
    new_send_custom_verification_email_step as new_send_custom_verification_email_step,
)
from ._generated.steps import new_send_email_step as new_send_email_step
from ._generated.steps import new_send_templated_email_step as new_send_templated_email_step
from ._generated.steps import (
    new_update_custom_verification_email_template_step as new_update_custom_verification_email_template_step,
)
from ._generated.steps import new_update_email_template_step as new_update_email_template_step
