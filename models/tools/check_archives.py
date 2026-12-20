from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import zipfile, re, json, sys, struct, stat, hashlib
from collections import Counter

stage, fbx = map(Path, sys.argv[1:])
direct = Path("models")
library = json.load(open("modules.json"))["library"]
counts = {k: v["triangles"] for k, v in library.items()}
assert len(counts) == 338
counts.update(rc_scanner=12804, rc_target=12564, quadrotor=6972)
for label, name in [
    ("Ford_Robotics", "LOD0"),
    ("Ford_Robotics_LOD1", "LOD1"),
    ("Ford_Robotics_LOD2", "LOD2"),
    *[(stem, "levels/" + stem) for stem in ("L1", "L2", "L3", "L4", "roof")],
]:
    with open(name + ".glb", "rb") as f:
        f.seek(12)
        size, tag = struct.unpack("<I4s", f.read(8))
        assert tag == b"JSON"
        doc = json.loads(f.read(size))
    counts[label] = sum(
        doc["accessors"][p["indices"]]["count"] // 3
        for n in doc["nodes"]
        if "mesh" in n
        for p in doc["meshes"][n["mesh"]]["primitives"]
    )
robots = set(
    "mabel_biped walk_biped walk_yellow walk_teal walk_mobile_arm walk_rc_pair garage_tracks fly_demonstrator manipulation_cell research_rover field_submersible maker_softbot lab_pair rc_scanner rc_target quadrotor".split()
)
assert len(robots) == 16 and robots <= counts.keys()
allfiles = set()
for group in ("building", "kit", "levels", "robots"):
    allfiles.update((direct / group).glob("**/*"))
allfiles.discard(direct / "kit/parts.csv")
assert len(allfiles) == 30
types = {"stl", "fbx", "obj"}


def source_digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").digest()


def verify(path):
    stem = path.stem
    group = path.parent.name
    if path.suffix != ".zip":
        target = fbx / group / path.name if group == "building" else stage / "kit" / path.name
        assert source_digest(target) == source_digest(path)
        return Counter([path.suffix])
    base = stem.split("-")[0]
    expect = robots if group == "robots" else set(library) if group == "kit" else {base}
    folder = stage / ("kit" if group in {"kit", "robots"} else base)
    included = types if "-" not in stem else {stem.split("-")[1].lower()}
    payload = {f"{n}.{suffix}" for n in expect for suffix in included}
    notices = {
        "LICENSE",
        "CITATION.cff",
        "textures/DejaVu.txt",
        "textures/Metal024.txt",
        "textures/Plaster007.txt",
        "textures/Sky.txt",
        "textures/SOURCES.md",
    }
    assert path.stat().st_size < 100 * 2**20
    with zipfile.ZipFile(path) as z:
        files = {a.filename[len(stem) + 1 :]: a for a in z.infolist()}
        assert len(files) == len(z.namelist()) == len({n.lower() for n in files})
        for relative, item in files.items():
            assert item.filename == stem + "/" + relative
            assert not item.flag_bits & 1
            assert item.compress_type == zipfile.ZIP_DEFLATED and stat.S_ISREG(item.external_attr >> 16)
            assert 0 < item.file_size and 0 < len(item.filename) < 130
            assert not re.search(r'[/\\]\.|[\x00-\x1f\\:*?"<>|]', item.filename)
        md = files.keys() - notices - payload - {"Read me.txt"}
        assert notices | payload | {"Read me.txt"} <= files.keys()
        if "obj" in included:
            mtl = z.read(files["Ford.mtl"]).decode()
            mats = set(re.findall(r"^newmtl (.+)$", mtl, re.M))
            imgs = set(re.findall(r"^(?:map_Kd|norm) (.+)$", mtl, re.M))
            assert md == imgs | {"Ford.mtl"}, (stem, md ^ imgs)
        else:
            assert not md, md
        for relative, item in files.items():
            if relative == "Read me.txt":
                txt = z.read(item).decode()
                assert "Sean Rice" in txt and "University of Michigan" in txt and "LICENSE" in txt
                continue
            p = Path(relative)
            compare = (
                p
                if relative in notices
                else fbx / ("kit" if p.stem in library else group) / p
                if p.suffix == ".fbx"
                else folder / p
            )
            data = z.read(item)
            assert hashlib.sha256(data).digest() == source_digest(compare), (stem, relative)
            if p.suffix == ".obj":
                assert data.count(b"\nf ") == counts[p.stem], (stem, relative)
                assert b"\nmtllib Ford.mtl\n" in data[:400]
                assert {m.decode() for m in re.findall(rb"\nusemtl ([^\n]+)", data)} <= mats
            elif p.suffix == ".stl":
                assert (
                    len(data) == 84 + 50 * counts[p.stem]
                    and struct.unpack_from("<I", data, 80)[0] == counts[p.stem]
                )
            elif p.suffix == ".fbx":
                assert data.startswith(b"Kaydara FBX Binary")
            elif p.suffix == ".jpg":
                assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
            assert not any(w in data for w in (b"/home/", b"/tmp/", b"/srv/", b"file://", b"/.cache/")), (
                stem,
                relative,
            )
        print(
            stem,
            "OK",
            len(payload),
            "assets,",
            len(md),
            "material files,",
            len(notices) + 1,
            "notices",
            flush=True,
        )
        return Counter(Path(n).suffix for n in payload)


with ThreadPoolExecutor(max_workers=5) as pool:
    print(sum(pool.map(verify, sorted(allfiles)), Counter()))
