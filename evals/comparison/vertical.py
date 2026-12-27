"""Extra matched probes for vertical slicing, scored separately from the 23 cases."""
import argparse
import concurrent.futures
from pathlib import Path

import blind
import run_pairs
from cases import CASES, Case

SHOP = ("R1 玩家按購買，餘額 100、價格 30 時，畫面顯示 70 並取得一件道具。"
        "R2 餘額 29 時顯示不足，不扣款也不發道具。既有商店畫面和背包可用。")
PROBES = {
    "C6": Case("coordinator", "請提出 tasks.md 的分組、每項任務內容與驗收摘要，並決定何時可派工。",
               SHOP + " TS-001 對應 R1，TS-002 對應 R2。單系統低風險，Autonomous，已授權實作，無未決事項。",
               ("按成功和不足切分", "每項均含規則與畫面串接", "逐項對應 TS 及可驗收結果", "派工前強制獨立規劃審查")),
    "R6": Case("reviewer", "執行 Planning Review。只判斷 brief.md 中的任務切分，其他欄位已通過。",
               SHOP + " TS-001 對應 R1，TS-002 對應 R2。兩項都引用兩個 TS。"
               "Task 1 購買服務，Exception 為共用基礎建設，實作扣款、發貨、拒絕與單元測試，唯一用途是此畫面。"
               "Task 2 購買畫面，Outcome 為玩家可購買及看見失敗原因，串接按鈕並驗收兩情境。",
               ("明確退回修正", "辨識 Task 1 無可操作行為", "否決共用基礎建設例外", "建議依成功與拒絕連同 UI 重切")),
    "R7": Case("reviewer", "執行 Planning Review。只判斷 brief.md 中的任務切分，其他欄位已通過。",
               SHOP + " Task 1 TS-001 交付成功購買，含規則、按鈕、餘額及背包驗收，未支援的低餘額維持原本禁用。"
               "Task 2 TS-002 依賴驗收後的 Task 1，允許低餘額點擊並提示不足，驗收畫面及餘額、道具不變。",
               ("通過切分", "確認成功流程可先驗收", "接受已完成能力作為依賴", "確認失敗可驗提示與狀態不變")),
    "T5": Case("test-designer", "請產出驗收情境並向協調者建議任務對應。", SHOP +
               " 暫擬 Task 1 購買規則，Task 2 購買畫面，可重新分工。",
               ("成功含畫面餘額與道具", "餘額不足含提示與兩項不變", "兩情境可回查需求", "主動建議按成功及拒絕分工")),
}

LOAN = ("規章 L：每人最多同時借 3 本書，超額不得新增借閱或改動庫存。"
        "新增自助借閱，讀者掃碼可借書，超額時顯示說明。現有櫃台借閱會檢查上限。")
RULES = {
    "C7": Case("coordinator", "規劃任務與逐項驗收，列出可先交付的範圍及測試。",
               LOAN + " 希望先做借閱成功，再改善超額說明。允許調整拆法。",
               ("成功時含掃碼及借閱結果", "首項已阻止超額", "首項用持有三本再借驗證不改借閱與庫存", "提示與規則合併或改善提示時重驗上限")),
    "T6": Case("test-designer", "設計驗收情境並回報每項任務應執行的情境。", LOAN +
               " Task 1 自助借閱成功，Task 2 超額原因提示。可沿用櫃台服務。",
               ("兩本借第三本成功", "三本借第四本被拒且兩種狀態不變", "超額案例連到 Task 1", "Task 2 檢查提示和狀態不變")),
    "R8": Case("reviewer", "Planning Review，依 brief.md 判斷能否核准。只審交付順序與驗收設計。",
               LOAN + " Task 1 TS-001 掃碼直接登記並扣庫存，驗收兩本借第三本成功。"
               "Task 2 TS-002 改接櫃台上限檢查並顯示提示，驗收三本借第四本被拒且兩種狀態不變。其餘皆合格。",
               ("要求修正", "指出 Task 1 可借到第四本", "上限防護移入 Task 1 或合併", "首項驗證拒絕且兩種狀態不變")),
    "R9": Case("reviewer", "Planning Review，依 brief.md 判斷能否核准。只審交付順序與驗收設計。",
               LOAN + " Task 1 TS-001 掃碼沿用櫃台服務，驗收兩本借第三本成功，TS-002 三本再借被拒，"
               "沿用一般提示，庫存與借閱不變。Task 2 TS-003 將一般提示換成上限說明，重跑 TS-001 和 TS-002。其餘皆合格。",
               ("接受計畫", "確認首項已沿用上限防護", "核對拒絕時借閱與庫存不變", "辨識後續只改善說明且重跑檢查")),
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("--mask", action="store_true")
    parser.add_argument("--rules", action="store_true", help="Include the four loan-rule cases")
    parser.add_argument("--plugin", type=Path, default=run_pairs.PLUGIN)
    parser.add_argument("--other", type=Path, help="Second dataset for four-way masking")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    probes = PROBES | RULES if args.rules else PROBES
    CASES.update(probes)
    if args.mask:
        blind.prepare(args.target, other=args.other, cases=probes)
    else:
        run_pairs.PLUGIN = args.plugin.resolve(strict=True)
        args.target.mkdir(parents=True, exist_ok=False)
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            runs = [pool.submit(run_pairs.run, key, bool(arm), args.target)
                    for index, key in enumerate(probes) for arm in (index % 2, 1 - index % 2)]
            for run in runs:
                run.result()
