// GET /v1/me: the one hand-written, realistic response (phase 0 step 7). Every value is fictitious on purpose: no real name,
// phone number, email address or postal address. The demo society and its data come with the S0-05 fixtures.
import type { components } from "@platform/api-client";
import { HttpResponse } from "msw";

export const demoMe: components["schemas"]["Me"] = {
  user_id: "00000000-0000-4000-8000-0000000000a1",
  display_name: "Demo Resident",
  phone_e164: "+910000000001",
  email: "demo.resident@example.invalid",
  preferred_language: "en",
  memberships: [
    {
      society_id: "00000000-0000-4000-8000-0000000000b1",
      society_name: "Demo Residency",
      role_keys: ["RES"],
      capabilities: ["res.directory.read", "res.resident.read", "fin.invoice.read", "com.notice.read"],
      unit_ids: ["00000000-0000-4000-8000-0000000000c1"],
      requires_mfa: false,
      block_scopes: null,
    },
  ],
  mfa_enrolled: false,
  platform_roles: [],
  session_state: "active",
};

export const getMe = () => HttpResponse.json(demoMe);
