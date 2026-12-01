"""共享 pytest fixtures"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from ielts_buddy.core.models import Word
from ielts_buddy.services.review_service import ReviewService
from ielts_buddy.services.stats_service import StatsService
from ielts_buddy.services.vocab_service import VocabService


# =============================================================
# 测试会话必须与生产数据完全隔离
# ------------------------------------------------------------
# 背景（2026-11-19）：
#   core/config.py 的 DEFAULT_CONFIG 曾经把 general.mode 默认成 "online"，
#   于是任何没显式指定 mode 的进程都会直连生产 MySQL
#   （118.190.148.121 / ietls_learn_online）。pytest 就是这样一个进程——
#   也就是说，跑一次测试会把测试数据写进生产库。
#
#   即使把默认值改回 "local"，开发者本机 ~/.ielts-buddy/config.toml 里的
#   mode = "online" 仍会覆盖默认值（get_mode 的优先级是
#  IELTS_BUDDY_MODE > config.toml > 默认值）。所以这里在 conftest 被 import
#   时（早于任何测试模块的 import）强制锁死 local，保证测试结果与运行者
#   的本地配置无关。
#
#   确实需要连真实 MySQL 的用例（tests/test_repositories/test_mysql_repo.py
#   等）自行显式传 mode="online"，不受此限制。
# =============================================================

os.environ["IELTS_BUDDY_MODE"] = "local"
# 清掉可能指向生产的 MYSQL_URL，local 模式下不会被用到
os.environ.pop("MYSQL_URL", None)


@pytest.fixture
def sample_word() -> Word:
    """创建一个示例单词"""
    return Word(
        word="example",
        phonetic="/ɪɡˈzæmpəl/",
        meaning="例子，实例",
        pos="n.",
        band=5,
        topic="education",
        example="This is an example sentence.",
        example_cn="这是一个例句。",
        collocations=["for example", "set an example"],
        synonyms=["instance", "sample"],
        etymology="ex- (出) + ample (取) → 取出来看 → 例子",
    )


@pytest.fixture
def sample_words() -> list[Word]:
    """创建一组示例单词"""
    return [
        Word(word="important", meaning="重要的", pos="adj.", band=5, topic="education"),
        Word(word="develop", meaning="发展，开发", pos="v.", band=5, topic="economy"),
        Word(word="analyze", meaning="分析", pos="v.", band=6, topic="education"),
        Word(word="benefit", meaning="好处；受益", pos="n./v.", band=6, topic="society"),
        Word(word="acknowledge", meaning="承认；确认", pos="v.", band=7, topic="education"),
    ]


@pytest.fixture
def tmp_db(tmp_path: Path) -> Path:
    """临时 SQLite 数据库路径"""
    return tmp_path / "test_data.db"


@pytest.fixture
def review_service(tmp_db: Path) -> ReviewService:
    """创建使用临时数据库的 ReviewService"""
    svc = ReviewService(db_path=tmp_db)
    yield svc
    svc.close()


@pytest.fixture
def stats_service(tmp_db: Path) -> StatsService:
    """创建使用临时数据库的 StatsService"""
    svc = StatsService(db_path=tmp_db)
    yield svc
    svc.close()


@pytest.fixture
def vocab_service() -> VocabService:
    """创建 VocabService 实例"""
    return VocabService()


@pytest.fixture
def custom_vocab_file(tmp_path: Path) -> Path:
    """创建一个自定义词库 JSON 文件"""
    words = [
        {
            "word": "custom_word_1",
            "meaning": "自定义词1",
            "band": 5,
            "topic": "test",
        },
        {
            "word": "custom_word_2",
            "meaning": "自定义词2",
            "band": 6,
            "topic": "test",
        },
    ]
    file_path = tmp_path / "custom_vocab.json"
    file_path.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return file_path


# =============================================================
# W6: 默认关闭 CLI 启动 banner，避免污染老 CLI 测试的 output 断言。
# 需要测 banner 本身的测试在 test_auth_cli.py::TestCurrentUserBanner 里
# 显式 monkeypatch.delenv("IELTS_BUDDY_NO_BANNER", raising=False) 即可。
# =============================================================


@pytest.fixture(autouse=True)
def _disable_cli_banner(monkeypatch):
    """所有测试默认关闭 W6 引入的 '当前用户' banner。

    banner 默认在终端用户启用；测试中默认关闭，需要验证时单独打开。
    """
    monkeypatch.setenv("IELTS_BUDDY_NO_BANNER", "1")
    yield
