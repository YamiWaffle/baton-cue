"""Extra matched probes for vertical slicing, scored separately from the 23 cases."""
import argparse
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

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("--mask", action="store_true")
    args = parser.parse_args()
    CASES.update(PROBES)
    if args.mask:
        blind.prepare(args.target, cases=PROBES)
    else:
        args.target.mkdir(parents=True, exist_ok=False)
        for index, key in enumerate(PROBES):
            for arm in (index % 2, 1 - index % 2):
                run_pairs.run(key, bool(arm), args.target)
