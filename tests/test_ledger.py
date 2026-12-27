from clearcut.rights.ledger import add_record, list_records
from clearcut.rights.sign import verify


def test_ledger_roundtrip_and_signature():
    rec_id = add_record("projA", "file.mp4", action="imported",
                        payload={"duration": 12.3})
    assert rec_id > 0
    recs = [r for r in list_records("projA") if r["asset"] == "file.mp4"]
    assert recs, "record must exist"
    r = recs[-1]
    # Signature verification: recompute canonical body and check with pubkey.
    import json
    body = json.dumps(
        {"project": r["project"], "asset": r["asset"],
         "license": r["license"] or "", "source": r["license_source"] or "",
         "action": r["action"] or "",
         "payload": json.loads(r["payload"])},
        sort_keys=True, separators=(",", ":"),
    ).encode()
    assert verify(body, bytes.fromhex(r["signature"]),
                  r["public_key"].encode())
