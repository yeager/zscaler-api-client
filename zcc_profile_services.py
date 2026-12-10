"""Read-only interpretation of documented Client Connector profile responses."""

from copy import deepcopy


def zcc_profile_records(payload, kind: str) -> list[dict]:
    """Accept documented lists and common transport envelopes, never scan names."""
    keys = ("policies",) if kind == "apps" else ("forwardingProfiles",)
    for _ in range(5):
        if isinstance(payload, list):
            if not all(isinstance(item, dict) for item in payload):
                raise ValueError("invalid_records")
            return deepcopy(payload)
        if not isinstance(payload, dict):
            break
        key = next((key for key in ("_payload", *keys, "data", "items", "records", "list", "results") if key in payload and isinstance(payload[key], (dict, list))), None)
        if key is None:
            break
        payload = payload[key]
    raise ValueError("unrecognized_response")


def _identifier(value) -> str:
    if isinstance(value, bool) or value is None:
        return ""
    return str(value).strip() if isinstance(value, (str, int)) else ""


def zcc_forwarding_links(app_profile: dict, inventory: list[dict]) -> list[dict]:
    """Link only explicit IDs; retain both embedded and inventory snapshots.

    App-profile reads embed PublicWebForwardingProfileContract in onNetPolicy.
    Some responses also expose the write contract's forwardingProfileId. A
    conflicting ID is evidence to inspect, never an assumed second assignment.
    """
    embedded = app_profile.get("onNetPolicy")
    embedded = embedded if isinstance(embedded, dict) and embedded else None
    embedded_id = _identifier(embedded.get("id")) if embedded else ""
    reference_id = _identifier(app_profile.get("forwardingProfileId"))
    ids = list(dict.fromkeys(value for value in (embedded_id, reference_id) if value))
    conflict = bool(embedded_id and reference_id and embedded_id != reference_id)
    links = []
    if embedded and not embedded_id:
        links.append({"id": "", "embedded": deepcopy(embedded), "inventory": None, "state": "unidentified"})
    settings_keys = {
        "forwardingProfileActions", "forwardingProfileZpaActions", "conditionType",
        "dnsServers", "dnsSearchDomains", "hostname", "trustedNetworkIds",
        "trustedNetworks", "trustedSubnets", "trustedDhcpServers", "trustedEgressIps",
        "trustedGateways", "evaluateTrustedNetwork", "skipTrustedCriteriaMatch",
    }
    for profile_id in ids:
        matches = [item for item in inventory if _identifier(item.get("id")) == profile_id]
        linked_embedded = deepcopy(embedded) if embedded_id == profile_id else None
        matched = deepcopy(matches[0]) if len(matches) == 1 else None
        state = "conflict" if conflict else "ambiguous" if len(matches) > 1 else "matched" if matched else "embedded" if linked_embedded else "unresolved"
        shared = settings_keys & (linked_embedded or {}).keys() & (matched or {}).keys()
        links.append({
            "id": profile_id, "embedded": linked_embedded, "inventory": matched,
            "state": state,
            "settings_differ": any(linked_embedded[key] != matched[key] for key in shared),
        })
    return links


def zcc_forwarding_sections(profile: dict) -> dict:
    """Preserve every action and network field, including unfamiliar settings."""
    return {
        "zia": deepcopy(profile.get("forwardingProfileActions")),
        "zpa": deepcopy(profile.get("forwardingProfileZpaActions")),
        "network": deepcopy({key: value for key, value in profile.items() if key not in {"forwardingProfileActions", "forwardingProfileZpaActions"}}),
    }
