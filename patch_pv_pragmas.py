"""Temporary patch script: fill empty pytmc pv names and add explicit io direction.

Audit findings #1416 (FB_BronkhorstMFM), #1456 (FB_12PVICI_EPS), #538 (FB_SelectorM3).
Run from the repository root, then delete this file.
"""
ROOT = "sample-delivery/Library/POUs"
TAB = b"\t"


def patch(path, replacements):
    data = open(path, "rb").read()
    for old, new in replacements:
        count = data.count(old)
        assert count == 1, (path, count, old[:80])
        data = data.replace(old, new)
    open(path, "wb").write(data)


# 1. FB_BronkhorstMFM: stMFM had an empty pv and no io.
patch(
    f"{ROOT}/Bronkhorst/FB_BronkhorstMFM.TcPOU",
    [(
        b"        {attribute 'pytmc' := '\r\n"
        b"            pv:\r\n"
        b"         '}\r\n"
        b"        stMFM" + TAB + b":" + TAB + b"ST_BhElFlow;\r\n",
        b"        {attribute 'pytmc' := '\r\n"
        b"            pv: FlowMeter\r\n"
        b"            io: io\r\n"
        b"         '}\r\n"
        b"        stMFM" + TAB + b":" + TAB + b"ST_BhElFlow;" + TAB
        + b"(* Bronkhorst EL-FLOW meter: published as <instance>:FlowMeter:Flow|Unit|Setpoint *)\r\n",
    )],
)

# 2. FB_12PVICI_EPS: fbNporValveEPS had pv: '' (io was already present).
patch(
    f"{ROOT}/VICI/EPS/FB_12PVICI_EPS.TcPOU",
    [(
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: ''\r\n"
        b"        io: io\r\n"
        b"    '}\r\n"
        b"    fbNporValveEPS : FB_ViciValveEPS;\r\n",
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: Valve\r\n"
        b"        io: io\r\n"
        b"    '}\r\n"
        b"    fbNporValveEPS : FB_ViciValveEPS;\t(* EPS logic for the 12-port valve: published as <instance>:Valve:... *)\r\n",
    )],
)

# 3. FB_SelectorM3: stSelector had an empty pv; stBaseIO, the four shakers and
#    astSelFM declared no io direction.
replacements = [
    (
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: IO\r\n"
        b"     '}\r\n"
        b"    stBaseIO : ST_M3DeviceBaseIO;\r\n",
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: IO\r\n"
        b"        io: io\r\n"
        b"     '}\r\n"
        b"    stBaseIO : ST_M3DeviceBaseIO;\r\n",
    ),
    (
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv:\r\n"
        b"     '}\r\n"
        b"    stSelector" + TAB + b":" + TAB + b"ST_SelectorM3;\r\n",
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: Selector\r\n"
        b"        io: io\r\n"
        b"     '}\r\n"
        b"    stSelector" + TAB + b":" + TAB + b"ST_SelectorM3;" + TAB
        + b"(* selector controls, valve status and flows: published as <instance>:Selector:... *)\r\n",
    ),
    (
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: Sensirion\r\n"
        b"     '}\r\n",
        b"    {attribute 'pytmc' := '\r\n"
        b"        pv: Sensirion\r\n"
        b"        io: io\r\n"
        b"     '}\r\n",
    ),
]
for idx in ("01", "02", "03", "04"):
    replacements.append((
        f"            pv: Shaker:{idx}\r\n".encode(),
        f"            pv: Shaker:{idx}\r\n            io: io\r\n".encode(),
    ))

patch(f"{ROOT}/Selectors/FB_SelectorM3.TcPOU", replacements)
print("patched ok")
