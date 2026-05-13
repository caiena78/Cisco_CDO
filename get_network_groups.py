import json
import sys
import requests
import argparse
import os

LIST_PARAMS = {
    "expanded": "true",
    "limit": 1000
}

TYPE_TO_COLLECTION = {
    "Host": "hosts",
    "Network": "networks",
    "Range": "ranges",
    "FQDN": "fqdns",
    "NetworkGroup": "networkgroups",
}

def parse_args():
    parser = argparse.ArgumentParser(
        description="Resolve FMC NetworkGroup members"
    )

    parser.add_argument(
        "networkgroup",
        help="NetworkGroup name (exact or substring match)"
    )

    parser.add_argument(
        "--domain-uuid",
        required=True,
        help="FMC Domain UUID"
    )

    parser.add_argument(
        "--base-url",
        required=True,
        help="Base CDO / cdFMC URL (ex: https://tenant.app.us.cdo.cisco.com)"
    )

    parser.add_argument(
        "--api-token",
        default=os.environ.get("CDO_API"),
        help="CDO API token (or set env var CDO_API)"
    )

    args = parser.parse_args()

    if not args.api_token:
        parser.error("API token must be supplied via --api-token or CDO_API env var")

    return args


def get_json(session, url, params=None):
    r = session.get(url, params=params)
    r.raise_for_status()
    return r.json()


def resolve_object(session, objects_url, ref):
    obj_type = ref.get("type")
    obj_id = ref.get("id")

    if obj_type not in TYPE_TO_COLLECTION or not obj_id:
        return None

    collection = TYPE_TO_COLLECTION[obj_type]
    url = f"{objects_url}/{collection}/{obj_id}"

    obj = get_json(session, url)
    if "value" in obj:
        return {
            "name": obj.get("name"),
            "type": obj_type,
            "value": obj["value"]
        }

    return None


def main():
    args = parse_args()

    objects_url = (
        f"{args.base_url}/api/fmc_config/v1/domain/"
        f"{args.domain_uuid}/object"
    )
    networkgroups_url = f"{objects_url}/networkgroups"

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {args.api_token}",
    }

    session = requests.Session()
    session.headers.update(headers)

    results = []
    url = networkgroups_url
    params = dict(LIST_PARAMS)

    while url:
        data = get_json(session, url, params=params)

        for group in data.get("items", []):
            name = group.get("name", "")
            if args.networkgroup in name:
                # literals
                for lit in group.get("literals", []):
                    if "value" in lit:
                        results.append({
                            "group": name,
                            "type": "Literal",
                            "value": lit["value"]
                        })

                # objects
                for obj_ref in group.get("objects", []):
                    resolved = resolve_object(session, objects_url, obj_ref)
                    if resolved:
                        resolved["group"] = name
                        results.append(resolved)

        next_link = data.get("paging", {}).get("next")
        url = f"{args.base_url}{next_link}" if next_link else None
        params = None

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()