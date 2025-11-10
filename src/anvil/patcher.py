from __future__ import annotations
import os
import tempfile
import pathlib
from git import Repo

class Patcher:
    def __init__(self, repo_root: str):
        self.repo_root = pathlib.Path(repo_root)
        self.repo = Repo(self.repo_root)

    def _ensure_branch(self, name_prefix: str="anvil/fix"):
        branch_name = f"{name_prefix}-auto"
        if branch_name not in self.repo.heads:
            self.repo.git.checkout('-b', branch_name)
        else:
            self.repo.git.checkout(branch_name)
        return branch_name

    def apply_unified_diff(self, diff_text: str, branch_prefix: str="anvil/fix") -> str:
        self._ensure_branch(branch_prefix)
        with tempfile.NamedTemporaryFile('w', delete=False, suffix='.patch') as f:
            f.write(diff_text)
            f.flush()
            patch_path = f.name
        try:
            self.repo.git.apply('--index', patch_path)
            self.repo.index.commit('ANVIL: apply patch')
            return self.repo.head.commit.hexsha
        finally:
            os.unlink(patch_path)
