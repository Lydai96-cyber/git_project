import json
from pathlib import Path

SAVE_PATH = Path("savegame.json")

STAGES = {
    1: {
        "name": "歐式宅邸玄關",
        "desc": "暴雨拍打雕花大門，地毯每次都歪向同一側。門把上有舊刻痕：『別只看腳下，先感受時間。』",
        "clue_base": "玄關地毯邊緣壓著一張折角紙條：『走進門看清格局，必要時用等（wait）觀察重啟。』",
        "clue_loop": "第 {loop} 次輪迴殘留：門框多了道刮痕，似乎有人曾想硬闖。",
        "exits": {"north": 2, "forward": 2},
        "need_action": None,
        "item": "褪色地圖",
        "rescued": None,
        "hint": ("先輸入 look 或 take 拿地圖，再用 walk 或 go 前往第 2 關。", "輸入 go north 就能推開玄關大門。"),
    },
    2: {
        "name": "鐘擺迴廊",
        "desc": "巨型座鐘敲響，地板裂開一道縫，上方吊燈隨著輪迴節奏晃動。",
        "clue_base": "前人刻字：『裂縫要跳（jump），晃動區要跑（run）過去。』",
        "clue_loop": "第 {loop} 次輪迴殘留：吊燈落下比上一輪慢半拍，節奏正在露餡。",
        "exits": {"east": 3, "south": 1},
        "need_action": "jump",
        "item": "懷錶碎片",
        "rescued": None,
        "hint": ("先輸入 jump 跨過裂縫，再輸入 go east。", "若被晃動卡住，試試 run 後再 go east。"),
    },
    3: {
        "name": "畫像書房",
        "desc": "整面牆掛滿歐式肖像，書桌抽屜上鎖，畫中人的視線正盯著你。",
        "clue_base": "桌角便條：『拿走舊鑰匙並用（use）它，才能翻開歷代冒險家的筆記。』",
        "clue_loop": "第 {loop} 次輪迴殘留：畫中人手裡多了一把銅鑰匙的輪廓。",
        "exits": {"north": 4, "west": 2},
        "need_action": None,
        "item": "書房鑰匙",
        "rescued": "學者艾琳",
        "hint": ("輸入 take 取得書房鑰匙，再輸入 use 打開暗格。", "解開後輸入 go north 前往鏡像中庭。"),
    },
    4: {
        "name": "鏡像中庭",
        "desc": "落地鏡映出上一輪的殘影，它替你壓住了地上的時間踏板。",
        "clue_base": "鏡面霧氣寫著：『用（use）共鳴器對齊殘影，別急著衝。』",
        "clue_loop": "第 {loop} 次輪迴殘留：殘影比你早一步舉起手，輪迴規律已現形。",
        "exits": {"north": 5, "south": 3},
        "need_action": "walk",
        "item": "共鳴音叉",
        "rescued": "旅人里歐",
        "hint": ("先輸入 walk 穩住腳步，再用 use 對齊殘影。", "完成後輸入 go north 前往逆流鐘塔。"),
    },
    5: {
        "name": "逆流鐘塔",
        "desc": "旋轉階梯忽升忽降，頂端祭壇就在眼前，必須一口氣衝上最後一段。",
        "clue_base": "石階銘文：『跳上斷階後立刻跑（run），別在半空猶豫。』",
        "clue_loop": "第 {loop} 次輪迴殘留：階梯逆流的時間縮短了，現在正是突破口。",
        "exits": {"north": 6, "south": 4},
        "need_action": "run",
        "item": "破陣符印",
        "rescued": "守鐘人諾亞",
        "hint": ("輸入 run 衝過逆流階梯，再輸入 go north。", "如果掉回起點，用 wait 觀察一次再衝。"),
    },
    6: {
        "name": "沙漏密室（彩蛋結局）",
        "desc": "傳說中的『琉璃沙漏』靜靜發光，受困的旅人們逐一被你救出。你伸手握住它——卻發現沙漏毫無反應，連一粒沙都不肯流動。",
        "clue_base": "沙漏底座刻著一行小字：『它只是容器，不是鑰匙。』",
        "clue_loop": "輪迴終於停止，但真正的控時之法仍在遠方等著你。",
        "exits": {},
        "need_action": None,
        "item": "琉璃沙漏（已失效）",
        "rescued": None,
        "hint": ("輸入 status 看結局結算與再啟程伏筆。", "輸入 restart 可重玩，或 quit 離開。"),
    },
}

DIR_ALIAS = {
    "n": "north", "north": "north", "北": "north", "往北": "north", "往北走": "north",
    "e": "east", "east": "east", "東": "east", "往東": "east", "往東走": "east",
    "s": "south", "south": "south", "南": "south", "往南": "south", "往南走": "south",
    "w": "west", "west": "west", "西": "west", "往西": "west", "往西走": "west",
    "go": "forward", "forward": "forward",
}

ACTION_ALIAS = {
    "walk": "walk", "走": "walk",
    "run": "run", "跑": "run", "衝": "run",
    "jump": "jump", "跳": "jump",
}

TIPS_PANEL = [
    "【操作提示欄・免背指令】",
    "walk / 走   ：穩健移動",
    "run  / 跑   ：衝刺過關",
    "jump / 跳   ：跨裂縫/斷階",
    "go [方向]   ：前進/切關",
    "look / 看   ：看線索與輪迴",
    "take / 拿   ：撿道具/救人",
    "use  / 用   ：解鎖/共鳴",
    "wait / 等   ：觸發下一輪迴",
    "bag / status / save / load",
]


class HourglassGame:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.stage = 1
        self.loop = 1
        self.steps = 0
        self.stamina = 100
        self.stance = "walk"
        self.bag: list[str] = []
        self.rescued: list[str] = []
        self.visited: set[int] = {1}
        self.acted_stages: set[int] = set()
        self.hint_level: dict[int, int] = {}

    def render(self) -> None:
        info = STAGES[self.stage]
        left_lines = [
            f"第 {self.stage}/6 關：{info['name']}（輪迴 #{self.loop}）",
            f"姿態：{self.stance}｜體力：{self.stamina}｜步數：{self.steps}",
            info["desc"],
            info["clue_base"],
            info["clue_loop"].format(loop=self.loop),
        ]
        if info["item"] and info["item"] not in self.bag:
            left_lines.append(f"可取得：{info['item']}（輸入 take）")
        if info["rescued"] and info["rescued"] not in self.rescued:
            left_lines.append(f"受困者：{info['rescued']}（輸入 take 協助脫困）")
        if info["exits"]:
            left_lines.append("出口：" + "、".join(info["exits"].keys()))
        else:
            left_lines.append("【彩蛋結局】琉璃沙漏無法啟動，你決定再次踏上尋找真正控時之法的旅程。")

        total = max(len(left_lines), len(TIPS_PANEL))
        print("\n" + "=" * 86)
        for i in range(total):
            l_txt = left_lines[i] if i < len(left_lines) else ""
            r_txt = TIPS_PANEL[i] if i < len(TIPS_PANEL) else ""
            print(f"{l_txt:<54} | {r_txt}")
        print("=" * 86)

    def do_stance(self, mode: str) -> None:
        cost = {"walk": 0, "run": 15, "jump": 10}[mode]
        if self.stamina < cost:
            print("體力不足，先輸入 wait 進入下一輪迴恢復吧！")
            return
        self.stamina -= cost
        self.stance = mode
        self.steps += 1
        self.acted_stages.add(self.stage)
        msg = {
            "walk": "你放輕腳步走過石板，沒有驚動任何機關。",
            "run": "你卯足全力衝刺，風聲在耳邊呼嘯！",
            "jump": "你俐落地起跳，穩穩跨過了危險裂縫！",
        }[mode]
        print(msg)

    def handle_go(self, arg: str) -> None:
        info = STAGES[self.stage]
        if not info["exits"]:
            print("已抵達第 6 關結局。輸入 status 看結算，或 restart 重玩。")
            return
        target = DIR_ALIAS.get(arg.lower(), "forward" if arg == "" else None)
        if target == "forward":
            target = "north" if "north" in info["exits"] else next(iter(info["exits"]))
        if not target or target not in info["exits"]:
            print("這個方向走不通，看右邊提示欄或輸入 look。")
            return

        need = info["need_action"]
        if need and self.stage not in self.acted_stages and target != "south":
            print(f"這關需要用 {need} 應對機關！先試試 {need} 再走。")
            return

        self.stage = info["exits"][target]
        self.steps += 1
        self.visited.add(self.stage)
        if self.stage == 6 and "琉璃沙漏（已失效）" not in self.bag:
            self.bag.append("琉璃沙漏（已失效）")
        self.render()

    def handle_command(self, raw: str) -> bool:
        text = raw.strip()
        if not text:
            print("請輸入指令（可參考右側提示欄）。")
            return True

        parts = text.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd in ("quit", "exit"):
            print("已離開豪宅。")
            return False
        if cmd == "restart":
            self.reset()
            print("已重新開始旅程。")
            self.render()
            return True
        if cmd in ("look", "看"):
            self.render()
            return True
        if cmd in ("wait", "等"):
            self.loop += 1
            self.stamina = 100
            self.steps += 1
            print(f"時間重新流轉——進入第 {self.loop} 次輪迴，體力已回滿。")
            self.render()
            return True
        if cmd in ACTION_ALIAS:
            self.do_stance(ACTION_ALIAS[cmd])
            return True
        if cmd in ("take", "拿"):
            info = STAGES[self.stage]
            got = False
            if info["item"] and info["item"] not in self.bag:
                self.bag.append(info["item"])
                print(f"取得：{info['item']}")
                got = True
            if info["rescued"] and info["rescued"] not in self.rescued:
                self.rescued.append(info["rescued"])
                print(f"救出受困者：{info['rescued']}")
                got = True
            if not got:
                print("這裡沒有可拿取或救援的對象了。")
            self.steps += 1
            return True
        if cmd in ("use", "用"):
            self.acted_stages.add(self.stage)
            print("你啟動了手邊的線索與共鳴，機關發出清脆聲響！")
            return True
        if cmd in ("bag", "背包"):
            print("道具：", ", ".join(self.bag) if self.bag else "無")
            print("已救出：", ", ".join(self.rescued) if self.rescued else "尚無")
            return True
        if cmd in ("status", "狀態"):
            hourglass_state = "已取得但無法啟動" if self.stage == 6 else "尚未取得"
            print(
                f"進度：{self.stage}/6｜輪迴：{self.loop}｜步數：{self.steps}｜"
                f"救出：{len(self.rescued)}/3｜琉璃沙漏：{hourglass_state}"
            )
            return True
        if cmd in ("hint", "提示"):
            hints = STAGES[self.stage]["hint"]
            idx = self.hint_level.get(self.stage, 0)
            print("提示：", hints[min(idx, len(hints) - 1)])
            self.hint_level[self.stage] = idx + 1
            return True
        if cmd in ("go", "move") or cmd in DIR_ALIAS:
            self.handle_go(arg if cmd in ("go", "move") else cmd)
            return True
        if cmd == "save":
            data = {
                "stage": self.stage,
                "loop": self.loop,
                "steps": self.steps,
                "stamina": self.stamina,
                "bag": self.bag,
                "rescued": self.rescued,
                "visited": sorted(self.visited),
                "acted_stages": sorted(self.acted_stages),
            }
            SAVE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"已存檔至 {SAVE_PATH}")
            return True
        if cmd == "load":
            if not SAVE_PATH.exists():
                print("找不到存檔。")
                return True
            data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
            self.stage = int(data.get("stage", 1))
            self.loop = int(data.get("loop", 1))
            self.steps = int(data.get("steps", 0))
            self.stamina = int(data.get("stamina", 100))
            self.bag = list(data.get("bag", []))
            self.rescued = list(data.get("rescued", []))
            self.visited = set(data.get("visited", [1]))
            self.acted_stages = set(data.get("acted_stages", []))
            print("已讀取存檔。")
            self.render()
            return True

        print("看不懂這個指令，試試 walk / run / jump / go / wait / look / take / use。")
        return True


def main() -> None:
    game = HourglassGame()
    game.render()
    while True:
        try:
            line = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print("\n已離開豪宅。")
            break
        if not game.handle_command(line):
            break


if __name__ == "__main__":
    main()
