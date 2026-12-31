"""FastAPI integration tests and UI cleanliness assertions."""

import asyncio
from pathlib import Path
from fastapi.testclient import TestClient
import pymupdf

from paddle_pdf_ocr.config import ConfigStore
from paddle_pdf_ocr.core.pipeline import QueueManager
from paddle_pdf_ocr.server import WEB_DIR, create_app


def _make_scan_pdf(path: Path) -> None:
    doc = pymupdf.open()
    p = doc.new_page(width=595, height=842)
    p.draw_rect(pymupdf.Rect(50, 50, 500, 120), color=(0, 0, 0))
    doc.save(str(path))
    doc.close()


def test_ui_assets_have_correct_title_and_zero_middle_dot_separators():
    html = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    js = (WEB_DIR / "app.js").read_text(encoding="utf-8")
    css = (WEB_DIR / "styles.css").read_text(encoding="utf-8")

    assert "<title>unSCAN</title>" in html
    assert ">unSCAN<" in html
    assert "settings-dialog-overlay" in html and "content-dialog-settings" in html
    assert "close-choice-overlay" in html and "picker-filter-bar" in html
    assert "cache-dir-overlay" in html and "btn-confirm-change-cache-dir" in html
    assert "unSCAN powered by Paddle OCR" in js
    assert "服务运行中" not in js
    assert "强制覆盖现有文字层" in js and "CCITT压缩" in js
    assert "恢复队列并直接开始" in js
    assert "task-dir-link" in js and 'onclick="openFolder(\'${t.id}\')" class="w-btn-std' not in js
    assert "bookStatusPillClass" in js and "w-pill-mono" in css
    assert "黛紫" in js and 'data-accent="purple"' in css
    assert 'data-accent="red"' not in css
    assert "亚克力浓度" in js and "背景光晕强度" in js
    assert "启动时自动检查更新" in js and "GitHub 仓库" in js
    assert "开源协议" not in js
    assert "content-dialog-settings" in css and "height: 516px;" in css
    assert "corner-shape" in css and "--cs: squircle" in css
    assert "--r-card: 24px;" in css and "--r-drop: 12px;" in css
    assert "--w-dialog-bg: #ffffff;" in css and "--w-dialog-bg: #2b2b2b;" in css
    assert "aspect-ratio: 1 / 1;" in css and ".dialog-header > div" in css
    assert "font-weight: 400;" in css
    assert "border-radius: 4px;" not in css
    assert "DEFAULT_VISIBLE_TASKS = 5" in js and "toggleQueueExpandAll" in js
    assert "pickerUncheckMatched" in js and "PDF 已有文字层" in js
    # User explicitly forbade any middle-dot separator across the UI
    assert "\u00b7" not in html
    assert "\u00b7" not in js
    assert "\u00b7" not in css


def test_scan_candidates_detects_existing_ocr_files_and_queued_items(tmp_path: Path):
    root = tmp_path / "library"
    sub = root / "vol2"
    sub.mkdir(parents=True)

    p_a = root / "alpha.pdf"
    p_b = root / "beta.pdf"
    p_c = sub / "gamma.pdf"
    _make_scan_pdf(p_a)
    _make_scan_pdf(p_b)
    _make_scan_pdf(p_c)

    # Pre-existing OCR outputs in the same directories
    (root / "alpha_OCR.pdf").write_bytes(b"%PDF-1.4\n")
    (root / "beta_OCR.md").write_text("# beta\n", encoding="utf-8")

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=tmp_path / ".cache", logs_dir=tmp_path / "logs")
    qm.add_paths([str(p_c)])
    client = TestClient(create_app(qm))

    res = client.post("/api/scan-paths", json={"paths": [str(root)]}).json()
    assert res["ok"] is True
    assert res["from_folder"] is True
    assert res["ignored_ocr"] == 1  # alpha_OCR.pdf ignored as input
    assert res["total_found"] == 3
    assert res["ocr_conflict_count"] == 2

    by_name = {c["display_name"]: c for c in res["candidates"]}
    assert by_name["alpha.pdf"]["has_ocr_pdf"] is True
    assert by_name["alpha.pdf"]["has_ocr_md"] is False
    assert by_name["beta.pdf"]["has_ocr_pdf"] is False
    assert by_name["beta.pdf"]["has_ocr_md"] is True
    assert by_name["gamma.pdf"]["in_queue"] is True
    assert by_name["gamma.pdf"]["has_ocr_pdf"] is False


def test_persistent_logs_and_unfinished_session_recovery(tmp_path: Path):
    books = tmp_path / "batch"
    books.mkdir()
    p_done = books / "done_book.pdf"
    p_wait = books / "wait_book.pdf"
    p_paused = books / "paused_book.pdf"
    p_err = books / "err_book.pdf"
    p_deleted = books / "deleted_book.pdf"
    for p in (p_done, p_wait, p_paused, p_err, p_deleted):
        _make_scan_pdf(p)

    store = ConfigStore(tmp_path / "config.json")
    logs_dir = tmp_path / "logs"

    # Session 1: populate mixed statuses and persist
    qm1 = QueueManager(config_store=store, cache_root=tmp_path / ".cache", logs_dir=logs_dir)
    qm1.add_paths([str(p_done), str(p_wait), str(p_paused), str(p_err), str(p_deleted)])
    qm1.tasks[0].status = "done"
    qm1.tasks[1].status = "waiting"
    qm1.tasks[2].status = "paused"
    qm1.tasks[3].status = "error"
    qm1.tasks[4].status = "waiting"
    qm1._save_session_snapshot()

    # Verify persistent run log file exists on disk
    log_files = list(logs_dir.glob("run_*.log"))
    assert len(log_files) == 1
    assert "本机服务已就绪" in log_files[0].read_text(encoding="utf-8")

    # Delete one book before Session 2 starts
    p_deleted.unlink()

    # Session 2: must detect exactly 3 recoverable unfinished books (wait, paused, error)
    qm2 = QueueManager(config_store=store, cache_root=tmp_path / ".cache", logs_dir=logs_dir)
    client2 = TestClient(create_app(qm2))

    snap = client2.get("/api/state").json()
    assert snap["recoverable_count"] == 3

    r_restore = client2.post("/api/session/restore").json()
    assert r_restore["ok"] is True
    assert r_restore["restored"] == 3
    restored_names = {t["display_name"] for t in r_restore["snapshot"]["tasks"]}
    assert restored_names == {"wait_book.pdf", "paused_book.pdf", "err_book.pdf"}
    assert r_restore["snapshot"]["recoverable_count"] == 0


def test_web_api_end_to_end_with_mocked_ocr(tmp_path: Path):
    src_dir = tmp_path / "books" / "history"
    src_dir.mkdir(parents=True)
    pdf_path = src_dir / "sample.pdf"
    _make_scan_pdf(pdf_path)

    async def fake_ocr(token: str, chunk_path: str, indices: list[int], engine: str):
        return [
            {
                "page_index": idx,
                "engine": engine,
                "width": 595,
                "height": 842,
                "prunedResult": {
                    "parsing_res_list": [
                        {"block_id": 0, "block_label": "number", "block_order": 0, "block_content": "7"},
                        {"block_id": 1, "block_label": "doc_title", "block_order": 1, "block_content": "测试章节"},
                        {"block_id": 2, "block_label": "text", "block_order": 2, "block_content": "这是一段中文测试内容。"},
                        {"block_id": 3, "block_label": "footnote", "block_order": 3, "block_content": "1. 应被移除的脚注"},
                    ],
                    "overall_ocr_res": {
                        "rec_texts": ["测试章节", "这是一段中文测试内容。"],
                        "rec_polys": [
                            [[60, 80], [240, 80], [240, 110], [60, 110]],
                            [[60, 140], [420, 140], [420, 165], [60, 165]],
                        ],
                    },
                },
            }
            for idx in indices
        ]

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=tmp_path / ".cache", logs_dir=tmp_path / "logs", api_caller=fake_ocr)
    app = create_app(qm)
    client = TestClient(app)

    # 1. Home page & state
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert "<title>unSCAN</title>" in r_home.text

    # 2. Theme toggle & options persistence
    assert client.post("/api/theme", json={"theme": "dark"}).json()["theme"] == "dark"
    opts = client.post("/api/options", json={"ccitt_compress": True}).json()["options"]
    assert opts["ccitt_compress"] is True

    # 3. Add multiple tokens
    r_tok = client.post("/api/tokens/add", json={"raw_text": "tok_aaa_11111111\ntok_bbb_22222222"}).json()
    assert r_tok["added"] == 2
    assert r_tok["snapshot"]["token_summary"]["total"] == 2

    # 4. Add folder recursively
    r_add = client.post("/api/tasks/add-paths", json={"paths": [str(tmp_path / "books")]}).json()
    assert r_add["added"] == 1

    # 5. Run queue to completion
    async def run_and_wait():
        ok, _ = await qm.start()
        assert ok is True
        if qm._worker_task:
            await qm._worker_task

    asyncio.run(run_and_wait())

    out_pdf = src_dir / "sample_OCR.pdf"
    out_md = src_dir / "sample_OCR.md"
    assert out_pdf.exists()
    assert out_md.exists()

    md_text = out_md.read_text(encoding="utf-8")
    assert "--- [第 7 页] ---" in md_text
    assert "# 测试章节" in md_text
    assert "这是一段中文测试内容。" in md_text
    assert "应被移除的脚注" not in md_text

    # Re-adding the same folder must ignore sample_OCR.pdf!
    r_readd = client.post("/api/tasks/add-paths", json={"paths": [str(tmp_path / "books")]}).json()
    assert r_readd["added"] == 0
    assert r_readd["ignored_ocr"] == 1


def test_scan_nested_folder_tree_with_empty_subfolders(tmp_path: Path):
    root = tmp_path / "library"
    sub_a = root / "A_历史"
    sub_a_deep = sub_a / "明清卷"
    sub_empty = root / "B_空目录"
    sub_only_ocr = root / "C_仅含OCR"

    for d in (root, sub_a, sub_a_deep, sub_empty, sub_only_ocr):
        d.mkdir(parents=True, exist_ok=True)

    _make_scan_pdf(root / "root_book.pdf")
    _make_scan_pdf(sub_a / "sub_book.pdf")
    _make_scan_pdf(sub_a_deep / "deep_book.pdf")
    _make_scan_pdf(sub_a_deep / "deep_book_OCR.pdf")
    _make_scan_pdf(sub_only_ocr / "already_done_OCR.pdf")

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=tmp_path / ".cache", logs_dir=tmp_path / "logs")
    client = TestClient(create_app(qm))

    res = client.post("/api/scan-paths", json={"paths": [str(root)]}).json()
    assert res["ok"] is True
    assert res["from_folder"] is True
    assert res["total_found"] == 3
    assert res["ignored_ocr"] == 2
    assert res["ocr_conflict_count"] == 1

    tree = res["tree"]
    assert len(tree) == 1
    root_node = tree[0]
    assert root_node["name"] == "library"
    assert root_node["pdf_count"] == 3
    assert len(root_node["files"]) == 1
    assert root_node["files"][0]["display_name"] == "root_book.pdf"

    child_map = {ch["name"]: ch for ch in root_node["children"]}
    assert set(child_map.keys()) == {"A_历史", "B_空目录", "C_仅含OCR"}

    # Nested folder A_历史 -> 明清卷
    node_a = child_map["A_历史"]
    assert node_a["pdf_count"] == 2
    assert len(node_a["files"]) == 1
    assert len(node_a["children"]) == 1
    node_deep = node_a["children"][0]
    assert node_deep["name"] == "明清卷"
    assert node_deep["pdf_count"] == 1
    assert node_deep["files"][0]["has_ocr_pdf"] is True

    # Empty subfolder preserved with pdf_count == 0
    assert child_map["B_空目录"]["pdf_count"] == 0
    assert child_map["B_空目录"]["files"] == []
    assert child_map["B_空目录"]["ignored_ocr_count"] == 0

    # Subfolder with only *_OCR.pdf preserved with pdf_count == 0 & ignored_ocr_count == 1
    assert child_map["C_仅含OCR"]["pdf_count"] == 0
    assert child_map["C_仅含OCR"]["files"] == []
    assert child_map["C_仅含OCR"]["ignored_ocr_count"] == 1


def test_cache_info_and_clear_api(tmp_path: Path):
    cache_root = tmp_path / "ocr_cache"
    book_dir = cache_root / "abcdef1234567890"
    leftover_tmp = book_dir / "tmp_aborted"
    leftover_tmp.mkdir(parents=True)
    (book_dir / "chunk_00001_00050.json").write_text('{"indices":[0],"pages":[{}]}', encoding="utf-8")
    (leftover_tmp / "seg_0001.pdf").write_bytes(b"%PDF-1.4\n" + b"0" * 4096)

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=cache_root, logs_dir=tmp_path / "logs")
    client = TestClient(create_app(qm))

    snap = client.get("/api/state").json()
    ci = snap["cache_info"]
    assert ci["cache_dir"] == str(cache_root)
    assert ci["book_dirs"] == 1
    assert ci["chunk_count"] == 1
    assert ci["total_bytes"] > 4096

    # Clearing while queue is running must be refused safely
    qm.queue_running = True
    r_blocked = client.post("/api/cache/clear").json()
    assert r_blocked["ok"] is False
    assert (book_dir / "chunk_00001_00050.json").exists()
    qm.queue_running = False

    # Clearing while idle removes chunk JSONs AND nested leftover tmp_* folders
    r_clear = client.post("/api/cache/clear").json()
    assert r_clear["ok"] is True
    assert r_clear["freed_bytes"] > 4096
    assert not book_dir.exists()
    assert cache_root.exists()
    after_ci = r_clear["snapshot"]["cache_info"]
    assert after_ci["total_bytes"] == 0
    assert after_ci["book_dirs"] == 0
    assert after_ci["chunk_count"] == 0


def test_appearance_config_defaults_and_clamping(tmp_path: Path):
    cfg_path = tmp_path / "config.json"
    cfg_path.write_text(
        '{"theme": "dark", "appearance": {"acrylic_enabled": true, "acrylic_tint_opacity_light": 1.8, "acrylic_tint_opacity_dark": 0.05}}',
        encoding="utf-8",
    )
    store = ConfigStore(cfg_path)
    qm = QueueManager(config_store=store, cache_root=tmp_path / "cache", logs_dir=tmp_path / "logs", is_desktop=True)
    client = TestClient(create_app(qm))

    snap = client.get("/api/state").json()
    assert snap["is_desktop"] is True
    app_cfg = snap["appearance"]
    assert app_cfg["acrylic_enabled"] is True
    assert app_cfg["acrylic_tint_opacity_light"] == 0.96
    assert app_cfg["acrylic_tint_opacity_dark"] == 0.20


def test_options_frozen_during_queue_and_unlocked_after_clear(tmp_path: Path):
    pdf_path = tmp_path / "book.pdf"
    _make_scan_pdf(pdf_path)

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=tmp_path / "cache", logs_dir=tmp_path / "logs")
    client = TestClient(create_app(qm))

    client.post("/api/tasks/add-paths", json={"paths": [str(pdf_path)]})
    # Idle queue before Start -> options editable
    assert client.get("/api/state").json()["options_locked"] is False
    assert client.post("/api/options", json={"ccitt_compress": True}).status_code == 200

    # Once started (even if paused with unfinished task) -> options strictly frozen (HTTP 409)
    qm.queue_started = True
    qm.tasks[0].status = "paused"
    assert client.get("/api/state").json()["options_locked"] is True
    r_locked = client.post("/api/options", json={"ccitt_compress": False})
    assert r_locked.status_code == 409

    # Manual clear queue unlocks options immediately
    r_clear = client.post("/api/tasks/clear-all").json()
    assert r_clear["ok"] is True
    assert r_clear["removed"] == 1
    assert r_clear["snapshot"]["options_locked"] is False
    assert client.post("/api/options", json={"ccitt_compress": False}).status_code == 200


def test_midnight_quota_reset_and_auto_resume(tmp_path: Path):
    pdf_path = tmp_path / "night_book.pdf"
    _make_scan_pdf(pdf_path)

    async def fake_ocr(token: str, chunk_path: str, indices: list[int], engine: str):
        return [
            {
                "page_index": idx,
                "engine": engine,
                "width": 595,
                "height": 842,
                "prunedResult": {
                    "parsing_res_list": [{"block_id": 0, "block_label": "text", "block_order": 0, "block_content": "午夜续跑测试"}],
                    "overall_ocr_res": {"rec_texts": ["午夜续跑测试"], "rec_polys": [[[50, 80], [200, 80], [200, 105], [50, 105]]]},
                },
            }
            for idx in indices
        ]

    store = ConfigStore(tmp_path / "config.json")
    qm = QueueManager(config_store=store, cache_root=tmp_path / "cache", logs_dir=tmp_path / "logs", api_caller=fake_ocr)
    qm.add_tokens_bulk("tok_quota_11111111\ntok_bad_22222222")
    # Mark token #1 exhausted yesterday, token #2 invalid
    toks = qm.token_pool.tokens
    toks[0].exhausted_dates = {"PP-StructureV3": "2026-12-14"}
    toks[0].exhausted_date = "2026-12-14"
    toks[0].status = "exhausted"
    toks[1].auth_status = "invalid"
    toks[1].status = "invalid"
    qm.token_pool.set_tokens(toks)

    qm.add_paths([str(pdf_path)])
    qm.tasks[0].status = "paused"
    qm.queue_started = True
    qm.paused_by_quota = True
    qm.tokens_exhausted_alert = True

    async def trigger_midnight():
        count, resumed = await qm.check_daily_quota_refresh_async(today="2026-12-15", auto_resume=True)
        assert count == 1
        assert resumed is True
        if qm._worker_task:
            await qm._worker_task

    asyncio.run(trigger_midnight())

    # Token #1 reset & used; token #2 stayed invalid; task completed; options unlocked!
    pub = qm.token_pool.public_list()
    assert pub[0]["status"] in ("ready", "active")
    assert pub[1]["status"] == "invalid"
    assert qm.tasks[0].status == "done"
    assert qm.options_locked is False
    assert (tmp_path / "night_book_OCR.pdf").exists()


def test_output_format_pdf_only_and_md_only(tmp_path: Path):
    async def fake_ocr(token: str, chunk_path: str, indices: list[int], engine: str):
        return [
            {
                "page_index": idx,
                "engine": engine,
                "width": 595,
                "height": 842,
                "prunedResult": {
                    "parsing_res_list": [
                        {"block_id": 0, "block_label": "doc_title", "block_order": 0, "block_content": "格式测试"},
                        {"block_id": 1, "block_label": "text", "block_order": 1, "block_content": "正文段落内容。"},
                    ],
                    "overall_ocr_res": {
                        "rec_texts": ["格式测试", "正文段落内容。"],
                        "rec_polys": [
                            [[60, 80], [220, 80], [220, 110], [60, 110]],
                            [[60, 140], [340, 140], [340, 165], [60, 165]],
                        ],
                    },
                },
            }
            for idx in indices
        ]

    # Case 1: PDF only
    dir_pdf = tmp_path / "case_pdf"
    dir_pdf.mkdir()
    pdf_1 = dir_pdf / "only_pdf.pdf"
    _make_scan_pdf(pdf_1)

    qm1 = QueueManager(
        config_store=ConfigStore(tmp_path / "cfg_pdf.json"),
        cache_root=tmp_path / "cache_pdf",
        logs_dir=tmp_path / "logs_pdf",
        api_caller=fake_ocr,
    )
    client1 = TestClient(create_app(qm1))
    opts1 = client1.post("/api/options", json={"output_format": "pdf"}).json()["options"]
    assert opts1["output_format"] == "pdf"
    qm1.add_tokens_bulk("tok_pdf_11111111")
    qm1.add_paths([str(pdf_1)])

    async def run_qm(qm):
        ok, _ = await qm.start()
        assert ok is True
        if qm._worker_task:
            await qm._worker_task

    asyncio.run(run_qm(qm1))
    assert (dir_pdf / "only_pdf_OCR.pdf").exists()
    assert not (dir_pdf / "only_pdf_OCR.md").exists()
    assert qm1.tasks[0].tags == []

    # Case 2: Markdown only
    dir_md = tmp_path / "case_md"
    dir_md.mkdir()
    pdf_2 = dir_md / "only_md.pdf"
    _make_scan_pdf(pdf_2)

    qm2 = QueueManager(
        config_store=ConfigStore(tmp_path / "cfg_md.json"),
        cache_root=tmp_path / "cache_md",
        logs_dir=tmp_path / "logs_md",
        api_caller=fake_ocr,
    )
    client2 = TestClient(create_app(qm2))
    opts2 = client2.post("/api/options", json={"output_format": "md"}).json()["options"]
    assert opts2["output_format"] == "md"
    qm2.add_tokens_bulk("tok_md_22222222")
    qm2.add_paths([str(pdf_2)])

    asyncio.run(run_qm(qm2))
    assert not (dir_md / "only_md_OCR.pdf").exists()
    assert (dir_md / "only_md_OCR.md").exists()
    assert qm2.tasks[0].tags == []
    assert qm2.tasks[0].output_pdf == ""
    assert qm2.tasks[0].output_md == str(dir_md / "only_md_OCR.md")


def test_change_cache_dir_api_and_persistence(tmp_path: Path):
    cfg_path = tmp_path / "config.json"
    init_cache = tmp_path / "cache_initial"
    new_cache = tmp_path / "cache_custom"

    store = ConfigStore(cfg_path)
    qm = QueueManager(config_store=store, cache_root=init_cache, logs_dir=tmp_path / "logs")
    client = TestClient(create_app(qm, folder_picker=lambda: str(new_cache)))

    # 1. Picker endpoint returns chosen folder
    r_pick = client.post("/api/cache/pick-dir").json()
    assert r_pick["ok"] is True
    assert r_pick["cancelled"] is False
    assert r_pick["path"] == str(new_cache)

    # 2. Refused cleanly while queue is running
    qm.queue_running = True
    r_busy = client.post("/api/cache/set-dir", json={"path": str(new_cache)}).json()
    assert r_busy["ok"] is False
    qm.queue_running = False

    # 3. Succeeds when idle, creates folder, updates runner & config.json
    r_set = client.post("/api/cache/set-dir", json={"path": str(new_cache)}).json()
    assert r_set["ok"] is True
    assert new_cache.is_dir()
    assert qm.cache_root == new_cache.resolve()
    assert qm.runner.cache_root == new_cache.resolve()
    assert r_set["snapshot"]["cache_info"]["cache_dir"] == str(new_cache.resolve())

    # 4. Reloading QueueManager without explicit cache_root restores persisted custom cache_dir
    qm_reloaded = QueueManager(config_store=ConfigStore(cfg_path), logs_dir=tmp_path / "logs")
    assert qm_reloaded.cache_root == new_cache.resolve()


def _make_text_pdf(path: Path) -> None:
    doc = pymupdf.open()
    for i in range(3):
        p = doc.new_page(width=595, height=842)
        p.insert_text((60, 100), f"Page {i + 1}: This is an already searchable PDF document with plenty of embedded text.")
    doc.save(str(path))
    doc.close()


def test_scan_candidates_detects_plain_md_and_embedded_text_layer(tmp_path: Path):
    folder = tmp_path / "books"
    folder.mkdir()
    p_both = folder / "both.pdf"
    p_md_plain = folder / "plain_md.pdf"
    p_text = folder / "searchable.pdf"
    p_clean = folder / "raw_scan.pdf"
    _make_scan_pdf(p_both)
    _make_scan_pdf(p_md_plain)
    _make_text_pdf(p_text)
    _make_scan_pdf(p_clean)

    (folder / "both_OCR.pdf").write_bytes(b"%PDF-1.4\n")
    (folder / "both_OCR.md").write_text("# both\n", encoding="utf-8")
    (folder / "plain_md.md").write_text("# plain md\n", encoding="utf-8")

    qm = QueueManager(
        config_store=ConfigStore(tmp_path / "config.json"),
        cache_root=tmp_path / "cache",
        logs_dir=tmp_path / "logs",
    )
    client = TestClient(create_app(qm))
    res = client.post("/api/scan-paths", json={"paths": [str(folder)]}).json()
    assert res["ok"] is True
    assert res["ignored_ocr"] == 1
    assert res["existing_ocr_pdf_count"] == 1
    assert res["existing_md_count"] == 2
    assert res["existing_text_layer_count"] == 1

    by_name = {c["display_name"]: c for c in res["candidates"]}
    assert by_name["both.pdf"]["has_ocr_pdf"] is True
    assert by_name["both.pdf"]["has_ocr_md"] is True
    assert by_name["plain_md.pdf"]["has_ocr_md"] is True
    assert by_name["plain_md.pdf"]["has_ocr_pdf"] is False
    assert by_name["searchable.pdf"]["has_text_layer"] is True
    assert by_name["raw_scan.pdf"]["has_text_layer"] is False


def test_appearance_accent_window_prefs_and_update_checker(tmp_path: Path):
    import httpx
    from paddle_pdf_ocr.core.updater import check_github_release, is_newer_version

    assert is_newer_version("v0.2.1", "0.2.0") is True
    assert is_newer_version("v0.2", "0.2.0") is False
    assert is_newer_version("v0.1.9", "0.2.0") is False

    shown_calls = 0
    appearance_events: list[dict] = []

    def on_show() -> None:
        nonlocal shown_calls
        shown_calls += 1

    def on_app_change(d: dict) -> None:
        appearance_events.append(d)

    async def fake_check():
        transport = httpx.MockTransport(
            lambda _req: httpx.Response(
                200,
                json={
                    "tag_name": "v0.3.0",
                    "html_url": "https://github.com/OMICRON1156/unSCAN/releases/tag/v0.3.0",
                },
            )
        )
        return await check_github_release(current_version="0.2.0", transport=transport)

    cfg_path = tmp_path / "config.json"
    qm = QueueManager(
        config_store=ConfigStore(cfg_path),
        cache_root=tmp_path / "cache",
        logs_dir=tmp_path / "logs",
        update_checker=fake_check,
    )
    client = TestClient(
        create_app(qm, appearance_change_cb=on_app_change, show_window_cb=on_show)
    )

    # Accent color & appearance sliders
    r_accent = client.post("/api/theme", json={"accent_color": "purple"}).json()
    assert r_accent["accent_color"] == "purple"

    r_app = client.post(
        "/api/appearance",
        json={"acrylic_enabled": False, "acrylic_tint_opacity_light": 0.85, "bloom_opacity": 0.4},
    ).json()
    assert r_app["appearance"]["acrylic_enabled"] is False
    assert r_app["appearance"]["acrylic_tint_opacity_light"] == 0.85
    assert r_app["appearance"]["bloom_opacity"] == 0.4
    assert len(appearance_events) == 1

    # Reset appearance defaults
    r_reset = client.post("/api/appearance", json={"reset": True}).json()
    assert r_reset["appearance"]["acrylic_enabled"] is True
    assert r_reset["appearance"]["bloom_opacity"] == 1.0
    assert r_reset["snapshot"]["accent_color"] == "blue"

    # Window preferences & single-instance show wake
    r_win = client.post("/api/window/prefs", json={"close_action": "tray", "tray_notifications": False}).json()
    assert r_win["window"]["close_action"] == "tray"
    assert r_win["window"]["tray_notifications"] is False
    r_show = client.post("/api/window/show").json()
    assert r_show["ok"] is True
    assert r_show["app"] == "unSCAN"
    assert shown_calls == 1

    # Update check & prefs
    r_upd = client.post("/api/updates/check").json()
    assert r_upd["ok"] is True
    assert r_upd["update_info"]["has_update"] is True
    assert r_upd["update_info"]["latest_version"] == "v0.3.0"

    r_pref = client.post("/api/updates/prefs", json={"auto_check_updates": False}).json()
    assert r_pref["auto_check_updates"] is False

    # External URL whitelist rejects arbitrary URLs
    assert client.post("/api/open-external", json={"url": "https://evil.example.com"}).status_code == 400


def test_session_restore_auto_start_branch(tmp_path: Path):
    pdf_path = tmp_path / "resume_auto.pdf"
    _make_scan_pdf(pdf_path)

    async def fake_ocr(token: str, chunk_path: str, indices: list[int], engine: str):
        return [
            {
                "page_index": idx,
                "engine": engine,
                "width": 595,
                "height": 842,
                "prunedResult": {
                    "parsing_res_list": [{"block_id": 0, "block_label": "text", "block_order": 0, "block_content": "自动恢复测试"}],
                    "overall_ocr_res": {"rec_texts": ["自动恢复测试"], "rec_polys": [[[50, 80], [200, 80], [200, 105], [50, 105]]]},
                },
            }
            for idx in indices
        ]

    store = ConfigStore(tmp_path / "config.json")
    logs_dir = tmp_path / "logs"

    qm1 = QueueManager(config_store=store, cache_root=tmp_path / "cache", logs_dir=logs_dir)
    qm1.add_tokens_bulk("tok_auto_11111111")
    qm1.add_paths([str(pdf_path)])
    qm1._save_session_snapshot()

    qm2 = QueueManager(config_store=store, cache_root=tmp_path / "cache", logs_dir=logs_dir, api_caller=fake_ocr)
    assert len(qm2.recoverable_tasks) == 1

    async def run_restore_and_start():
        restored, started, _ = await qm2.restore_previous_session_async(auto_start=True)
        assert restored == 1
        assert started is True
        if qm2._worker_task:
            await qm2._worker_task

    asyncio.run(run_restore_and_start())
    assert qm2.tasks[0].status == "done"
    assert (tmp_path / "resume_auto_OCR.pdf").exists()


def test_wake_existing_instance_ignores_explorer_and_cleans_stale_lock(tmp_path: Path, monkeypatch):
    from paddle_pdf_ocr import desktop

    lock_path = tmp_path / "instance.json"
    monkeypatch.setattr(desktop, "default_instance_lock_path", lambda: lock_path)

    # No lock file: must return False even if an Explorer tab titled "unSCAN" exists
    assert desktop._wake_existing_instance() is False

    # Stale lock file pointing to an unused port: must return False and remove stale lock
    lock_path.write_text('{"port": 1, "pid": 999999}', encoding="utf-8")
    assert desktop._wake_existing_instance() is False
    assert not lock_path.exists()

