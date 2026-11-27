# -*- coding: utf-8 -*-
"""公式引擎（MathJax tex-svg）的定位、下载与校验。

引擎不纳入仓库（约 2 MB），首次使用 `coursekit fetch` 下载到：
- 仓库根目录 assets/（开发时），或
- 用户缓存 ~/.cache/coursekit/（安装后）。

可用环境变量 COURSEKIT_MATHJAX 指定已有文件。
"""
import hashlib
import os
import urllib.request
from pathlib import Path

MATHJAX_URL = "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js"
# sha256 of mathjax 3.2.2 tex-svg.js
MATHJAX_SHA256 = "d4295dc33744836935c1399feece5159577b34c5c8ffb9f1c6324cd82e03a882"


def _repo_root() -> Path:
    # src/coursekit/assets.py -> src -> repo root
    return Path(__file__).resolve().parents[2]


def default_path() -> Path:
    env = os.environ.get("COURSEKIT_MATHJAX")
    if env:
        return Path(env)
    local = _repo_root() / "assets" / "mathjax-tex-svg.js"
    if local.exists():
        return local
    cache = Path.home() / ".cache" / "coursekit" / "mathjax-tex-svg.js"
    return cache if cache.exists() else local


def verify(path: Path) -> bool:
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return digest == MATHJAX_SHA256


def ensure(dest=None, force: bool = False) -> Path:
    """确保引擎存在；不存在则下载并校验。返回路径。"""
    target = Path(dest) if dest else default_path()
    if target.exists() and not force:
        if verify(target):
            return target
        # 存在但校验失败：重新下载
    target.parent.mkdir(parents=True, exist_ok=True)
    print("[fetch] 下载 MathJax 3.2.2 -> %s" % target)
    urllib.request.urlretrieve(MATHJAX_URL, target)
    if not verify(target):
        raise SystemExit("MathJax 校验失败（sha256 不匹配），请删除后重试：%s" % target)
    print("[fetch] 校验通过（sha256 %s…）" % MATHJAX_SHA256[:12])
    return target
