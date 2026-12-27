"""Run with python -B check.py. Uses only project-local sample copies."""
import struct
import uuid
import xml.etree.ElementTree as ET
import shutil
from converter import ROOT, CACHE, environment, batch, convert, pages, destination, Path

environment()
work = CACHE / uuid.uuid4().hex
work.mkdir()
a,b = [work / name for name in ("Một hình.pdf","Second.pdf")]
for file in (a,b):
    shutil.copyfile(ROOT / "tests" / "Mạch RLC.pdf",file)
assert pages("2,1-2",2) == [2,1]
assert destination(Path("C:/Examples/a.pdf")) == ROOT / "Output"
assert destination(a) == ROOT / "Output"
# Keep test artifacts isolated from real exports.
import converter
converter.destination = lambda pdf: work
progress = []
assert batch([a,b],"both","1",False,False,print,progress.append) == 0
assert progress == [25,50,75,100]
for source in (a,b):
    svg = ET.parse(source.with_suffix(".svg")).getroot()
    assert svg.get("width") == "360pt"
    assert svg.findall(".//{*}path") and not svg.findall(".//{*}image")
    data = source.with_suffix(".emf").read_bytes()
    pos, codes = 0, set()
    while pos < len(data):
        code,size = struct.unpack_from("<II",data,pos)
        assert size >= 8
        codes.add(code)
        pos += size
    assert pos == len(data) and code == 14
    assert {5,54} <= codes and not codes.intersection([76,77,78,79,80,81,114,116])
target = a.with_suffix(".svg")
stamp = target.stat().st_mtime_ns
convert(a,"svg","2")
assert target.stat().st_mtime_ns == stamp
convert(a,"svg","2",overwrite=True)
assert ET.parse(target).getroot().get("width") == "432pt"
convert(b,"emf","2",crop=True,overwrite=True)
assert struct.unpack_from("<i",b.with_suffix(".emf").read_bytes(),32)[0] < 15000
assert batch([a],"svg","3",False,True,print) == 1
assert ET.parse(target).getroot().get("width") == "432pt"
for file in (a,b):
    for ext in (".pdf",".svg",".emf"):
        file.with_suffix(ext).unlink()
work.rmdir()
print("PASS")
