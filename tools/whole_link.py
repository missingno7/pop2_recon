"""Whole-image link of the accepted sources with pinned RTLink/Plus 6.10, compared with the original PRINCE.EXE.

Every accepted component is compiled under its module basename, the modules of `link/` (data no component owns yet)
are added, the game libraries are built from `layout/link-plan.json`, the Microsoft libraries are used unmodified, and
the linker's output is loaded by the same oracle reader as the original. Nothing is patched: the run-time library is
the shipped RTLUTILS.LIB 6.10 in which the pinned Microsoft LIB replaces the two accepted modules rebuilt for the
original's older revision (`rtlutils` in the plan), and the C run-time library is the combined MLIBCE.LIB that MSC 6.00 SETUP
builds from its component libraries. No module is generated.

Build and Verify are separate: `--build-only` compiles, assembles and links POP.EXE and POP.MAP without the original
EXE (the oracle is not even loaded); the default and `--check` also compare the result with the original.

The report grants no ownership. It says which bytes of a real link differ, so a wrong name, data order, alignment or
missing definition shows up as a difference."""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

from assembler import verify_assembler
from common import ROOT, project_path, read_json, require, sha
from compiler import CompileError, compile_c, header_pins, load_lock
from omf import OmfReader
from oracle import Oracle

PLAN = ROOT / "layout/link-plan.json"
DGROUP = 0x3302


def pinned(spec):
    path = Path(spec["path"])
    data = path.read_bytes()
    require(sha(data) == spec["sha256"], f"Pinned link input changed: {path}")
    return data


def dos(argv, cwd, timeout):
    """One MS-DOS Player process in its staging directory; returns its output."""
    lock = load_lock()["runner"]
    env = {"PATH": str(cwd), "MSDOS_PATH": str(cwd), "TEMP": ".", "TMP": ".", "MSDOS_TEMP": ".",
           "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows")}
    done = subprocess.run([lock["path"], *lock["options"], *argv], cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return done.stdout.decode("latin1", "replace")


def assemble(source, basename, work, profile="masm510"):
    """The pinned assembler under a module basename (MASM puts it in THEADR)."""
    spec = verify_assembler(profile)
    work.mkdir(parents=True, exist_ok=True)
    for old in work.glob("*"):
        old.unlink()
    text = source.decode("ascii").replace("\r\n", "\n").replace("\n", "\r\n")
    (work / f"{basename}.ASM").write_bytes(text.encode("ascii"))
    lock = load_lock()["runner"]
    env = {"PATH": spec["directory"], "MSDOS_PATH": spec["directory"], "TEMP": ".", "TMP": ".", "MSDOS_TEMP": ".",
           "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows")}
    names = [*spec["options"], f"{basename}.ASM"] if spec.get("driver") == "ml" else [f"{basename}.ASM,{basename}.OBJ,NUL,NUL;"]
    done = subprocess.run([lock["path"], *lock["options"], spec["executable"], *names],
                          cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = work / f"{basename}.OBJ"
    if done.returncode or not out.is_file():
        raise CompileError(done.stdout.decode("latin1"))
    return out.read_bytes()


def build(name, module, out):
    """Object bytes of one plan entry, compiled under `module` (cached by source, flags and basename)."""
    if name.startswith("link:"):
        row = next(m for m in read_json(ROOT / "link/modules.json") if m["name"] == name[5:])
        source = project_path(row["source"]).read_bytes()
        require(sha(source) == row.get("source_sha256"), f"Link module changed without its pin: {name}")
    else:
        row = read_json(ROOT / f"recipes/{name}.json")
        source = project_path(row["source"]).read_bytes()
        require(sha(source) == row["source_sha256"], f"Canonical source changed without acceptance: {name}")
    language = row.get("language", "c")
    pins = header_pins(source.decode("ascii")) if language == "c" else {}
    require(name.startswith("link:") or pins == row.get("includes", {}), f"Project headers changed without acceptance: {name}")
    key = sha(json.dumps([sha(source), row["profile"], row.get("flags"), module, language, pins]).encode())[:24]
    cached = out / "cache" / f"{key}.obj"
    if cached.is_file():
        return no_link_code(name, cached.read_bytes())
    work = out / "compile" / re.sub(r"\W", "_", name)
    if language == "asm":
        data = assemble(source, module, work, row["profile"])
    else:
        result = compile_c(source.decode("ascii"), row["profile"], flags=row["flags"], basename=module, workdir=work)
        if not result.ok:
            raise CompileError(result.log)
        data = result.obj_bytes
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(data)
    return no_link_code(name, data)


def no_link_code(name, data):
    """`link/` modules supply data and names only: an initialized byte in a CODE-class segment would be code that no
    accepted component owns."""
    if name.startswith("link:"):
        module = OmfReader().read(data, name)
        code = [d["name"] for d in module.segment_defs if d["class"].upper().endswith("CODE")
                and any(e > s for s, e in module.initialized_ranges.get(d["name"], []))]
        require(not code, f"{name} initializes code segments {code}")
    return data


def make_library(stage, name, members):
    """An OMF library with the pinned Microsoft LIB, members in the given order."""
    (stage / "LIB.EXE").write_bytes(pinned(read_json(PLAN)["tools"]["lib"]))
    lines = [f"{name}.LIB", "y"] + [f"+{m}.OBJ &" for m in members[:-1]] + [f"+{members[-1]}.OBJ", "NUL", ";"]
    (stage / "LIB.RSP").write_bytes(("\r\n".join(lines) + "\r\n").encode("ascii"))
    log = dos([str((stage / "LIB.EXE").resolve()), "@LIB.RSP"], stage, 300)
    require((stage / f"{name}.LIB").is_file(), "LIB failed: " + log[-400:])
    for m in members:
        (stage / f"{m}.OBJ").unlink()           # only reachable through the library


def combined_library(stage, library):
    """A combined run-time library as MSC 6.00 SETUP builds it: the component libraries appended in order with LIB
    (MLIBCE.LIB = MLIBCR + LIBH + EM + MLIBFP). One library lets a pass take members one member needs from another
    component (`_fmemmove` of LIBH calls `__aFahdiff` of MLIBCR) in library order."""
    (stage / "LIB.EXE").write_bytes(pinned(read_json(PLAN)["tools"]["lib"]))
    parts = []
    for number, component in enumerate(library["components"]):
        (stage / f"PART{number}.LIB").write_bytes(pinned(component))
        parts.append(f"+PART{number}.LIB")
    lib_run(stage, library["name"], parts, create=True)
    require((stage / f"{library['name']}.LIB").is_file(), "LIB failed to build " + library["name"])
    for number in range(len(parts)):
        (stage / f"PART{number}.LIB").unlink()


def lib_run(stage, name, operations, create=False):
    """One LIB run on `name`.LIB with the given operations, through an answer file (the command line is too short)."""
    lines = [f"{name}.LIB"] + (["y"] if create else []) + [f"{op} &" for op in operations[:-1]] + [operations[-1], "NUL", ";"]
    (stage / "LIB.RSP").write_bytes(("\r\n".join(lines) + "\r\n").encode("ascii"))
    log = dos([str((stage / "LIB.EXE").resolve()), "@LIB.RSP"], stage, 300)
    (stage / f"{name}.BAK").unlink(missing_ok=True)
    return log


def rtlutils(plan, out, stage):
    """RTLUTILS.LIB in `stage`: the shipped 6.10 library in which each accepted rebuilt module (`tools/manager_asm.py`)
    replaces its member, built with the pinned Microsoft LIB. LIB appends a replaced module, and the linker takes library
    members in library order, so the members from the first replaced one onward are taken out and put back in their
    original order (`LIB RTLUTILS -+RTCOMMON -+EXPAND;` would move both behind everything else and change the link)."""
    (stage / "LIB.EXE").write_bytes(pinned(plan["tools"]["lib"]))
    (stage / "RTLUTILS.LIB").write_bytes(pinned(plan["tools"]["rtlutils"]))
    dos([str((stage / "LIB.EXE").resolve()), "RTLUTILS,LISTING.TXT;"], stage, 300)
    listing = (stage / "LISTING.TXT").read_text(encoding="latin1")
    members = [m.group(1).upper() for m in re.finditer(r"^(\S+)\s+Offset: ([0-9a-f]+)H", listing, re.M | re.I)]
    (stage / "LISTING.TXT").unlink()
    replaced = {row["basename"].upper() for row in plan["rtlutils"]}
    require(replaced <= set(members) and len(members) == len(set(members)), "RTLUTILS.LIB lacks a rebuilt module")
    tail = members[min(members.index(n) for n in replaced):]
    for row in plan["rtlutils"]:
        (stage / f"{row['basename']}.OBJ").write_bytes(build(row["module"], row["basename"], out))
    lib_run(stage, "RTLUTILS", [f"-{'' if m in replaced else '*'}{m}" for m in tail])
    log = lib_run(stage, "RTLUTILS", [f"+{m}.OBJ" for m in tail])
    for m in tail:
        (stage / f"{m}.OBJ").unlink()
    require((stage / "RTLUTILS.LIB").is_file(), "LIB failed: " + log[-400:])


def link(out):
    """Compile, build the libraries, link once; returns (EXE bytes, MAP text, number of generated variables)."""
    plan = read_json(PLAN)
    stage = out / "stage"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    objects, files = {}, {}

    def add(name):
        row = plan["modules"][name]
        objects[name] = build(name, row["basename"], out)
        files[name] = row["file"]
    for name in plan["modules"]:
        add(name)
    for name, data in objects.items():
        (stage / f"{files[name]}.OBJ").write_bytes(data)
    root, members = list(plan["root"]), {lib["name"]: list(lib.get("members", [])) for lib in plan["libraries"]}
    lines = ["SYNTAX FREEFORMAT", "VERBOSE", "MAP", "OUTPUT POP", *plan["options"], "VECTOROFF"]
    # The original's first object symbol has id 51 = 40 + 11, but its THRONE vectors are not among the first 40 names
    # (docs/rtlink.md). Names in ALWAYS and UNDEFINE lines are registered while the script is read, in script order,
    # before any FILE: `UNDEFINE ALERT_20` (the alert templates' library member is taken in the first GAMEA pass) is
    # one of the five, `UNDEFINE DUMPTABLE` another, three are unknown. Placeholders keep the symbol numbers.
    lines += [f"ALWAYS {n}" for n in plan["vectors"]] + [f"UNDEFINE {n}" for n in plan["undefine"]]
    lines += [f"ALWAYS UNKNOWN_{k}" for k in range(plan["unknown_prefix_names"])]
    lines += [f"FILE {files[n]}" for n in root]

    def sections(area, indent):
        out_lines = [indent + "BEGINAREA"]
        for section in area:
            out_lines += [f"{indent}  VECTORON"] if section.get("vectors") else []
            out_lines += [f"{indent}  SECTION = {section['name']}", f"{indent}    COMPRESS ON"]
            out_lines += [f"{indent}    FILE {files[n]}" for n in section["files"]]
            out_lines += [f"{indent}    MODULE {m}" for m in section.get("modules", [])]
            for nested in section.get("areas", []):
                out_lines += sections(nested, indent + "    ")
        return out_lines + [indent + "ENDAREA"]
    for area in plan["areas"]:
        lines += sections(area, "")
    for library in plan["libraries"]:
        lines.append(f"LIBRARY {library['name']}")
        if "members" in library:
            make_library(stage, library["name"], [files[n] for n in members[library["name"]]])
        elif "components" in library:
            combined_library(stage, library)
        else:
            (stage / f"{library['name']}.LIB").write_bytes(pinned(library))
    (stage / "LINK.ARF").write_bytes(("\r\n".join(lines) + "\r\n").encode("ascii"))
    rtlutils(plan, out, stage)
    pinned(plan["tools"]["rtlink"])
    log = dos([plan["tools"]["rtlink"]["path"], "@LINK.ARF"], stage, 900)
    (out / "link.log").write_text(log, encoding="latin1")
    require((stage / "POP.EXE").is_file(), "RTLink wrote no executable: " + log[-600:])
    return (stage / "POP.EXE").read_bytes(), (stage / "POP.MAP").read_text(encoding="latin1"), 0   # nothing is generated


def load_linked(candidate, oracle):
    """The linker's output through the oracle reader (its own descriptor table, its own overlay expander)."""
    import overlay_expand
    import oracle as oracle_module
    profile = dict(oracle.profile)
    name = candidate.find(b"\0POP.EXE\0")
    require(name > 0, "No overlay manager in the linked image")
    profile["descriptor_table_file_offset"] = name - 2 - 18 * profile["descriptor_count"]
    profile["payload_shortfall_by_overlay"] = {
        str(profile["first_overlay_id"] + profile["descriptor_count"] - 1): -len(candidate) % 16}
    original_expand = oracle_module.expand
    oracle_module.expand = lambda data, mz, prof, overlay_id, payload, paragraphs: overlay_expand.emulate(
        data, mz, prof["expander_entry"], payload, paragraphs)
    try:
        return Oracle(candidate, profile)
    finally:
        oracle_module.expand = original_expand


def relocation_tables(spaces, data):
    """(file offset, record count) of every relocation table: the MZ one and one per overlay."""
    count, = struct.unpack_from("<H", data, 6)
    offset, = struct.unpack_from("<H", data, 0x18)
    return [(offset, count)] + [(s.descriptor["relocation_file_offset"], s.descriptor["relocation_count"])
                                for name, s in spaces.items() if name != "root"]


def file_comparison(candidate, linked, oracle):
    """The two files byte for byte: how many bytes differ, how many of those lie outside the relocation tables, and
    whether every table holds the same records with none twice (then their order cannot change the loaded program)."""
    tables = relocation_tables(oracle.spaces, oracle.data)
    inside, same = set(), len(candidate) == len(oracle.data) and tables == relocation_tables(linked.spaces, candidate)
    for offset, count in tables:
        inside.update(range(offset, offset + 4 * count))
        mine, original = ([data[offset + 4 * i:offset + 4 * i + 4] for i in range(count)]
                          for data in (candidate, oracle.data))
        same = same and sorted(mine) == sorted(original) and len(set(original)) == count
    different = [i for i, (a, b) in enumerate(zip(candidate, oracle.data)) if a != b]
    return {"file_bytes_different": len(different), "relocation_tables_same_records": same,
            "file_bytes_different_outside_relocations": sum(i not in inside for i in different) +
            abs(len(candidate) - len(oracle.data))}


def compare(candidate, oracle):
    """Per space: size, differing bytes, relocation sets; plus the MZ header and the overlay payload bytes."""
    linked = load_linked(candidate, oracle)
    report = {"mz_header_equal": candidate[:0x1E] == oracle.data[:0x1E], "file_size": len(candidate),
              "original_file_size": len(oracle.data), "spaces": {}}
    for space_name, space in oracle.spaces.items():
        mine = linked.spaces[space_name]
        count = min(space.size, mine.size)
        different = [i for i in range(count) if space.data[i] != mine.data[i]]
        sites = [(r["image_offset"], r["stored_word"]) for r in space.relocations]
        own = [(r["image_offset"], r["stored_word"]) for r in mine.relocations]
        runs = []
        for i in different:
            if runs and i - runs[-1][1] <= 8:
                runs[-1][1] = i + 1
            else:
                runs.append([i, i + 1])
        row = {"size": space.size, "linked_size": mine.size, "different": len(different) + space.size - count,
               "relocations": len(sites), "relocations_missing": len(set(sites) - set(own)),
               "relocations_same_position": sum(a == b for a, b in zip(sites, own)), "ranges": runs[:60]}
        if space_name != "root":
            row["payload_equal"] = (oracle.data[space.file_offset:space.file_offset + space.descriptor["file_payload_size"]] ==
                                    candidate[mine.file_offset:mine.file_offset + mine.descriptor["file_payload_size"]])
        report["spaces"][space_name] = row
    total = sum(r["size"] for r in report["spaces"].values())
    equal = total - sum(r["different"] for r in report["spaces"].values())
    report.update(file_comparison(candidate, linked, oracle))
    report.update(bytes_total=total, bytes_equal=equal, identical=candidate == oracle.data,
                  relocations_in_order=sum(r["relocations_same_position"] for r in report["spaces"].values()))
    return report


KEPT = ("bytes_total", "bytes_equal", "generated_variables", "mz_header_equal", "relocations_in_order",
        "file_bytes_different_outside_relocations", "relocation_tables_same_records")


def build_only(out):
    """Compile and link into `out` without the original: POP.EXE and POP.MAP; returns the number of generated variables.
    Objects compiled earlier in `out` are reused when source, flags and name are equal."""
    out.mkdir(parents=True, exist_ok=True)
    exe, text, generated = link(out)
    (out / "POP.EXE").write_bytes(exe)
    (out / "POP.MAP").write_text(text, encoding="latin1")
    return generated


def claims_at_map_addresses(text):
    """Every accepted claim's public lies at its target address in the linker map (same space, same linear address):
    the whole link places each claimed public where the component's acceptance put it. Returns the number checked."""
    names = text[text.index("Publics by Name"):text.index("Publics by Value")]
    placed = {}
    for seg, off, kind, name, overlay in re.findall(
            r"^ ([0-9A-F]{4}):([0-9A-F]{4})  (Res|Ovl)  (\S+)(?: \(([0-9A-F]+)H\))?", names, re.M):
        space = "root" if kind == "Res" else f"overlay-{int(overlay, 16)}"
        placed.setdefault(name.upper(), set()).add((space, int(seg, 16) * 16 + int(off, 16)))
    checked, wrong = 0, []
    for owner in read_json(ROOT / "layout/manifest.json")["owners"]:
        claims = read_json(project_path(owner["recipe"])).get("claims", [])
        for claim in claims:
            if claim["target_id"] != owner["target_id"]:
                continue
            if claim.get("unexported"):
                # A PROC the module does not export has no map name; its exported siblings fix the shared placement.
                require(any(not c.get("unexported") for c in claims), f"No exported claim places {claim['public']}")
                continue
            space, seg, off = claim["target_id"].split(":")
            public = claim["public"].upper()
            at = set().union(*(placed.get(p, set()) for p in (public, "_" + public, "@" + public)))
            checked += 1
            if (space, int(seg, 16) * 16 + int(off, 16)) not in at:
                wrong.append(f"{claim['public']} {claim['target_id']}")
    require(not wrong, f"Claimed publics not at their accepted address in POP.MAP: {wrong[:10]}")
    return checked


def relink(out, oracle):
    """Link into `out` and compare with the oracle."""
    generated = build_only(out)
    report = compare((out / "POP.EXE").read_bytes(), oracle)
    report["generated_variables"] = generated
    report["claims_at_map_address"] = claims_at_map_addresses((out / "POP.MAP").read_text(encoding="latin1"))
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    return report


def require_not_worse(report):
    """The recorded result may only be improved (evidence/whole-link.json). `relocations_in_order` is a measure only:
    until the original symbol order is recovered, most positions agree by chance and any declaration moves them."""
    best = read_json(ROOT / "evidence/whole-link.json")
    require(set(best) == set(KEPT), "evidence/whole-link.json does not list the kept values")
    require(report["bytes_total"] == best["bytes_total"] and report["bytes_equal"] >= best["bytes_equal"] and
            report["mz_header_equal"] >= best["mz_header_equal"] and
            report["generated_variables"] <= best["generated_variables"] and
            report["relocation_tables_same_records"] >= best["relocation_tables_same_records"] and
            report["file_bytes_different_outside_relocations"] <= best["file_bytes_different_outside_relocations"],
            f"Whole link got worse: {({k: report[k] for k in KEPT})} against {best}")


def verify(out, oracle):
    """The validation's whole link: every object compiled again, nothing reused."""
    shutil.rmtree(out, ignore_errors=True)
    report = relink(out, oracle)
    require_not_worse(report)
    return report


def summary(report):
    order = ("; the file differs from the original only in the order of relocation records"
             if report["relocation_tables_same_records"] and not report["file_bytes_different_outside_relocations"]
             else "")
    return (f"whole link: {report['bytes_equal']} of {report['bytes_total']} image bytes equal, "
            f"{report['file_bytes_different']} file bytes differ, {report['generated_variables']} generated variables" +
            ("; the file equals the original" if report["identical"] else order))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="build/workers/whole_link", help="working directory (under build/workers/)")
    parser.add_argument("--check", action="store_true", help="fail if the result is worse than evidence/whole-link.json")
    parser.add_argument("--record", action="store_true", help="write evidence/whole-link.json (integrating writer)")
    parser.add_argument("--build-only", action="store_true", help="compile and link only; the original EXE is not read")
    args = parser.parse_args()
    if args.build_only:
        require(not (args.check or args.record), "--build-only does not compare, so it cannot --check or --record")
        generated = build_only(project_path(args.output))
        print(f"built {args.output}/POP.EXE and POP.MAP ({generated} generated variables); not compared")
        return
    report = relink(project_path(args.output), Oracle.load())
    for name, row in report["spaces"].items():
        print(f"{name:11} {row['size']:6} bytes, {row['different']:5} differ; relocations {row['relocations']:4}, "
              f"missing {row['relocations_missing']}, in original order {row['relocations_same_position']}"
              + ("" if row.get("payload_equal", True) else "; file payload differs"))
    print(summary(report))
    if args.check or args.record:
        require_not_worse(report)   # a worse result is never recorded
    if args.record:
        (ROOT / "evidence/whole-link.json").write_text(json.dumps({k: report[k] for k in KEPT}, indent=1) + "\n",
                                                       newline="\n")


if __name__ == "__main__":
    main()
