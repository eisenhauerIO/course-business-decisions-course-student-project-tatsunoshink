"""Download original provider responses without overwriting earlier files."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

raw = Path("data/raw")
bis = "https://data.bis.org/static/bulk/"
archive = "https://raw.githubusercontent.com/iacoviel/iacoviel.github.io/master/gpr_archive_files/"
urls = {
    "gpr/gpr_vintages_2025.tar.xz": archive + "gpr_vintages_2025.tar.xz",
    "exchange_rates/WS_XRU_csv_col.zip": bis + "WS_XRU_csv_col.zip",
    "vix/VIXCLS.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS",
    "policy_rates/WS_CBPOL_csv_col.zip": bis + "WS_CBPOL_csv_col.zip",
}

countries = "AUS CAN CHE DNK DEU GBR JPN NOR NZL SWE BRA CHL COL ISR KOR MEX PHL POL ZAF THA".split()
for folder, flow, key in [
    ("policy_rates", "MFS_IR", "MFS166_RT_PT_A_PT.M"),
    ("cpi", "CPI", "CPI._T.IX.M"),
    ("industrial_production", "PI", "IND.SA_IX.M"),
]:
    areas = "+".join(countries + (["USA"] if flow == "MFS_IR" else []))
    urls[f"{folder}/{flow}.csv"] = (
        f"https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/{flow}/~/{areas}.{key}"
    )


def get(item):
    name, url = item
    path = raw / name
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = path.with_suffix(path.suffix + ".json")
    if path.exists():
        info = json.loads(meta.read_text())
        if (
            info["url"] != url
            or info["sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()
        ):
            raise ValueError(f"Conflicting local file {path}")
        return info
    headers = (
        {"Accept": "application/vnd.sdmx.data+csv;version=2.0.0"}
        if "api.imf.org" in url or "sdmx.oecd.org" in url
        else {}
    )
    r = requests.get(url, timeout=120, headers=headers)
    r.raise_for_status()
    b = r.content
    signature = {
        ".xlsx": b"PK",
        ".xz": bytes.fromhex("fd377a585a00"),
        ".zip": b"PK",
        ".csv": b"",
    }[path.suffix]
    if not b.startswith(signature) or (
        path.suffix == ".csv"
        and (b"," not in b[:500] or b.lstrip()[:1] in (b"{", b"<"))
    ):
        raise ValueError((name, b[:100]))
    info = dict(
        file=name,
        url=url,
        retrieved=datetime.now(timezone.utc).isoformat(),
        sha256=hashlib.sha256(b).hexdigest(),
        bytes=len(b),
    )
    with path.open("xb") as file:
        file.write(b)
    meta.write_text(json.dumps(info, indent=2))
    return info


if __name__ == "__main__":
    failures = []
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(get, item) for item in urls.items()]
        for job in jobs:
            try:
                print(job.result(), flush=True)
            except Exception as error:
                failures.append(str(error))
    if failures:
        raise SystemExit("\n".join(failures))
