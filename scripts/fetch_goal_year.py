"""Download the ORACC pages of the Goal-Year Texts (ADART VI) with their translations."""

import argparse
import json
import ssl
import sys
import time
import zipfile
from pathlib import Path



def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", type=Path, required=True, help="Babylonian_Dating checkout")
    ap.add_argument("--zip", type=Path, required=True, help="adsd-adart6.zip from ORACC")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--project", default="adsd/adart6")
    args = ap.parse_args()

    sys.path.insert(0, str(args.pipeline / "scripts" / "source"))
    import fetch_texts  # the pipeline's own page reader

    # fetch_texts.ctx() needs /etc/ssl/cert.pem, which Ubuntu lacks. SSL_CERT_FILE supplies the CA bundle.
    fetch_texts._ctx = ssl.create_default_context()

    with zipfile.ZipFile(args.zip) as z:
        members = json.loads(z.read(f"{args.project}/catalogue.json"))["members"]
    ids = sorted(members)[: args.limit or None]
    with args.out.open("w") as fh:
        for i, tablet in enumerate(ids, 1):
            rec = fetch_texts.fetch_one(args.project, tablet)
            if rec is None:
                raise RuntimeError(f"download failed for {tablet}")
            rec["catalogue"] = members[tablet]
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            time.sleep(0.3)
            if i % 30 == 0:
                print(i, len(ids), flush=True)


if __name__ == "__main__":
    main()
