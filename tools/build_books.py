#!/usr/bin/env python3
import argparse
import json
import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path
from source_fingerprint import fingerprint_source
from tex_native_gate import inspect_package
from pdf_quality import validate_pdf
parser = argparse.ArgumentParser(description="Compile existing book packages without replacing protected PDFs")
parser.add_argument("--root", default="books", help="Package root relative to repository (e.g. stage/books)")
args = parser.parse_args()
repository = Path(__file__).resolve().parents[1]
root = (repository / args.root).resolve()
if not root.is_relative_to(repository.resolve()):
    parser.error("--root must be inside the repository")
if not root.is_dir():
    print("No package directory:", args.root)
    raise SystemExit(0)
for qa_path in sorted(root.rglob("qa.json")):
    folder=qa_path.parent
    if not (folder/"qa.json").is_file() or not (folder/"main.tex").is_file():
        continue
    data=json.loads((folder/"qa.json").read_text("utf-8"))
    if root == (repository/"stage/books").resolve() and data.get("draft_complete") is not True:
        print(folder.name,"skipped: incomplete OCR draft; no partial PDF")
        continue
    data.setdefault("notes", [])
    # Preserve reviewed and manually edited PDFs, even when QA status is stale.
    if (folder/".reviewed-lock").exists() or data.get("verified") is True:
        print(folder.name,"skipped: reviewed")
        continue
    if (folder/"main.pdf").exists():
        print(folder.name,"skipped: existing PDF protected")
        continue
    native_issues = inspect_package(folder)
    if native_issues:
        data["compiled"] = False
        data["status"] = "noneditable_embedded_images_rejected"
        data["notes"].append("LaTeX must be editable text/TikZ, not screenshots: " +
                             "; ".join(native_issues[:8]))
        (folder/"qa.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n","utf-8")
        print(folder.name,data["status"])
        continue
    try:
        source_digest_before = fingerprint_source(folder)
        with tempfile.TemporaryDirectory() as tmp:
            proc=subprocess.run(["latexmk","-xelatex","-halt-on-error","-interaction=nonstopmode",
                                 "-file-line-error","-output-directory="+tmp,"main.tex"],
                                cwd=folder,text=True,stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,timeout=2700)
            target=Path(tmp)/"main.pdf"
            if (proc.returncode==0 and target.is_file() and target.stat().st_size>1024
                    and target.open("rb").read(5)==b"%PDF-"):
                if fingerprint_source(folder) != source_digest_before:
                    raise RuntimeError("source changed during compilation; refusing stale PDF")
                # Protect users from silently blank Chinese PDFs. This gate
                # is run on the temporary compiled PDF *before* copying it
                # into books/, and it is not an assertion of math correctness.
                cjk_audit = validate_pdf(target, folder/"main.tex")
                data["chinese_pdf_qa"] = cjk_audit
                if not cjk_audit["passed"]:
                    raise RuntimeError("Compiled PDF failed Chinese/font QA: " +
                                       "; ".join(cjk_audit["errors"][:8]))
                shutil.copy2(target,folder/"main.pdf")
                digest=hashlib.sha256()
                with (folder/"main.pdf").open("rb") as stream:
                    for block in iter(lambda:stream.read(4*1024*1024),b""):
                        digest.update(block)
                data["compiled"]=True
                data["compiled_pdf_sha256"]=digest.hexdigest()
                data["compiled_source_sha256"]=source_digest_before
                data["compile_engine"]="latexmk -xelatex"
                if isinstance(data.get("review"),dict):
                    data["review"]["latex_compile_checked"]=True
                data["status"]="source_compiled_pending_pdf_match" if str(data.get("status","")).startswith("source_recovered") else "compiled_unverified"
                data.setdefault("notes", []).append("编译成功并不代表识别正确，必须逐页逐题复核")
            else:
                data["compiled"]=False
                data["status"]="latex_compile_failed"
                data["notes"].append("LaTeX error: "+proc.stdout[-1600:])
    except Exception as exc:
        data["compiled"]=False
        data["status"]="latex_compile_failed"
        data["notes"].append(str(exc)[:700])
    (folder/"qa.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n","utf-8")
    print(folder.name,data["status"])

# Post-compile PDF completeness checks are called by the workflow.
