"""Check a pinned requires-port4cj revision with an official macOS arm64 SDK archive."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PORT = "requires-port4cj"
REV = "799a088377fff38cb3e3b4eef01ef501aafc5914"
SDK = json.loads((HERE / "sdk.json").read_text())
SEEDS = ("0", "1", "42", "24301", "20261021", "20261114", "2147483648", "4294967295")
INVALID = ["", " ", "\t", "-1", "4294967296", "1.5", "NaN", "Infinity", "abc", "+1", "0x2a", "1e2", "42\n", "１２"]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def prepare(work, version, archive):
    require(digest(archive) == SDK[version]["sha256"], "Wrong SDK archive")
    subprocess.run(["tar", "-xf", archive, "-C", work], check=True)
    sdk = work / "cangjie"
    # Bundled LLD cannot parse the arm64e.x1 targets in Apple's 27.3 SDK.
    # Redirect only the freshly extracted private linker symlink.
    linker = sdk / "third_party/llvm/bin/ld64.lld"
    require(linker.is_symlink() and linker.readlink() == Path("lld"), linker)
    wrapper = work / "darwin-ld"
    wrapper.write_text('#!/bin/sh\nexec /usr/bin/xcrun ld -no_fixup_chains "$@"\n')
    wrapper.chmod(0o700)
    linker.unlink()
    linker.symlink_to(wrapper)
    node = Path(shutil.which("node"))
    (work / "home").mkdir()
    (work / "tmp").mkdir()
    return dict(HOME=str(work / "home"), CJPM_HOME=str(work / "home/.cjpm"),
                TMPDIR=str(work / "tmp") + "/", LANG="en_US.UTF-8",
                CANGJIE_HOME=str(sdk), SDKROOT=os.environ.get("SDKROOT") or subprocess.check_output(
                    ["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip(),
                DYLD_LIBRARY_PATH=f"{sdk}/runtime/lib/darwin_aarch64_cjnative:{sdk}/tools/lib",
                PATH=f"{sdk}/bin:{sdk}/tools/bin:{node.parent}:/usr/bin:/bin:/usr/sbin:/sbin")


def verify(version, archive):
    work = Path(tempfile.mkdtemp(prefix=f"port-{version}-", dir=Path.cwd()))
    print(work, flush=True)
    env = prepare(work, version, archive)
    logs = work / "logs"
    logs.mkdir()
    steps = []

    def run(directory, *args, seed=None, invalid=False):
        local = env.copy()
        if seed is not None:
            local["UPSTREAM_SEED"] = seed
        if invalid:
            args = (shutil.which("node"), *args[1:])
            local["PATH"] = str(work / "empty")
        result = subprocess.run(args, cwd=work / directory, env=local, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
        output = result.stdout
        log = f"{len(steps)+1:03}.log"
        (logs / log).write_text(output.replace(str(work), "<work>"))
        steps.append(dict(cwd=directory, argv=[Path(args[0]).name, *args[1:]], seed=seed,
                          emptyPath=invalid, exit=result.returncode, log=log))
        (logs / "steps.json").write_text(json.dumps(steps, indent=2) + "\n")
        print(version, len(steps), directory, *args, repr(seed), result.returncode, flush=True)
        if invalid:
            require(result.returncode != 0 and "UPSTREAM_SEED must contain decimal digits" in output, output)
        else:
            require(result.returncode == 0, output[-2500:])
        return output.strip()

    info = {"sdk": version, "sha256": SDK[version]["sha256"], "commit": REV,
            "linker": run(".", "xcrun", "ld", "-version_details"),
            "appleSDK": Path(env["SDKROOT"]).resolve().name,
            "arch": run(".", "uname", "-m"), "macOS": run(".", "sw_vers", "-productVersion"),
            "build": run(".", "sw_vers", "-buildVersion"), "node": run(".", "node", "-v"),
            "cjc": run(".", "cjc", "-v"), "cjpm": run(".", "cjpm", "-v")}
    (logs / "environment.json").write_text(json.dumps(info, indent=2) + "\n")
    require(info["arch"] == "arm64" and version in info["cjc"] and version in info["cjpm"]
            and "aarch64-apple-darwin" in info["cjc"], info)
    for binary in ("cangjie/bin/cjc", "cangjie/tools/bin/cjpm"):
        require("Mach-O 64-bit executable arm64" in run(".", "file", binary), binary)
    data = subprocess.check_output(["git", "-C", HERE.parents[1], "archive", f"--prefix={PORT}/", REV])
    subprocess.run(["tar", "-xf", "-", "-C", work], input=data, check=True)
    example = PORT + "/examples/basic"
    for directory in (PORT, example):
        run(directory, "cjpm", "clean")
    for mode, flags in (("release", []), ("debug", ["-g"])):
        run(PORT, "cjpm", "build", *flags)
        output = run(PORT, "cjpm", "test", *flags, "--no-color", "--no-progress")
        require("PASSED: 9, SKIPPED: 0, ERROR: 0" in output and "FAILED: 0" in output, output)
        run(example, "cjpm", "run", *flags)
        exe = f"target/{mode}/bin/main"
        require("Mach-O 64-bit executable arm64" in run(example, "file", exe), exe)

    generated = work / PORT / "target/upstream-compat/src/main.cj"
    hashes = {}
    for seed in (*SEEDS, None, "00042"):
        output = run(PORT, "node", "scripts/check_upstream.cjs", seed=seed)
        require("Upstream compatibility: 11970 cases passed" in output, output)
        key = "20261021" if seed is None else str(int(seed))
        require(hashes.setdefault(key, digest(generated)) == digest(generated), key)
    (logs / "corpora.json").write_text(json.dumps(hashes, indent=2) + "\n")
    (work / "empty").mkdir()
    before = digest(generated)
    for value in INVALID:
        run(PORT, "node", "scripts/check_upstream.cjs", seed=value, invalid=True)
        require(digest(generated) == before, value)
    (logs / "passed").write_text(version + "\n")
    print("PASS", version, flush=True)


if __name__ == "__main__":
    require(platform.system() == "Darwin" and platform.machine() == "arm64", "Native Apple Silicon only")
    if len(sys.argv) != 3 or sys.argv[1] not in SDK:
        sys.exit("Usage: python3 verify.py SDK_VERSION SDK_ARCHIVE")
    verify(sys.argv[1], Path(sys.argv[2]).resolve())
