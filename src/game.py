import json
from pathlib import Path

SAVE_PATH = Path("savegame.json")

# 終端機顏色設定（區分劇情、提示、NPC對話、操作指令）
class Color:
    RESET = "\033[0m"
    TITLE = "\033[1;33m"   # 亮黃色：關卡標題
    STORY = "\033[0;37m"   # 暖白色：純劇情
    HINT = "\033[0;33m"    # 鵝黃色：線索與提示
    CMD = "\033[0;36m"     # 湖水綠：快捷指令提示
    NPC = "\033[0;35m"     # 柔和紫：NPC 對話
    SYS = "\033[0;32m"     # 柔綠色：系統通知（存檔、取得道具）


STAGES = {
    1: {
        "name": "歐式宅邸玄關",
        "story": "暴雨拍打雕花大門，地毯每次都歪向同一側。\n門把上有道舊刻痕：『別只看腳下，先感受時間。』",
        "clue": "地毯邊壓著一張紙條：『試著走進門看看，必要時等待（wait）觀察輪迴。』",
        "exits": {"north": 2, "forward": 2},
        "need_action": None,
        "item": "褪色地圖",
        "npc": None,
    },
    2: {
        "name": "鐘擺迴廊",
        "story": "巨型座鐘敲響三聲，地板突然裂開一道縫，上方吊燈正隨著時間節奏晃動。",
        "clue": "牆上留著前人的刻字：『裂縫要跳（jump）過去，就能抵達東側。』",
        "exits": {"east": 3, "south": 1},
        "need_action": "jump",
        "item": "懷錶碎片",
        "npc": None,
    },
    3: {
        "name": "畫像書房",
        "story": "整面牆掛滿歐式肖像，書桌抽屜上著鎖。\n角落傳來細微的聲音，有人似乎被困在書櫃後方。",
        "clue": "先輸入 talk 跟受困者對話，或 take 拿取書房鑰匙，再往北走。",
        "exits": {"north": 4, "west": 2},
        "need_action": None,
        "item": "書房鑰匙",
        "npc": {
            "name": "學者艾琳",
            "lines": [
                "「終於有人進來了……這座宅邸的時間一直在重複。」",
                "「我記下前人留下的規律了，拿著這個提示往北走吧！」",
            ],
        },
    },
    4: {
        "name": "鏡像中庭",
        "story": "落地鏡映出上一輪的殘影，它替你壓住了地上的時間踏板。",
        "clue": "鏡面霧氣寫著：『放輕腳步走（walk）過去，別驚動機關。』",
        "exits": {"north": 5, "south": 3},
        "need_action": "walk",
        "item": "共鳴音叉",
        "npc": {
            "name": "旅人里歐",
            "lines": [
                "「你看到鏡子裡的自己了嗎？那是上一輪留下的你。」",
                "「只要穩穩地走（walk）過去，踏板就會為你打開通路。」",
            ],
        },
    },
    5: {
        "name": "逆流鐘塔",
        "story": "旋轉階梯忽升忽降，頂端的沙漏祭壇就在眼前。",
        "clue": "石階銘文：『趁著階梯停住的那一瞬間，快跑（run）上去！』",
        "exits": {"north": 6, "south": 4},
        "need_action": "run",
        "item": "破陣符印",
        "npc": {
            "name": "守鐘人諾亞",
            "lines": [
                "「輪迴已經開始鬆動了，最後這段階梯只能用跑（run）的！」",
                "「去拿到琉璃沙漏，把大家一起帶出去吧。」",
            ],
        },
    },
    6: {
        "name": "沙漏密室",
        "story": (
            "傳說中的『琉璃沙漏』靜靜發光，受困的旅人們逐一被你救出。\n"
            "你伸手握住它——卻發現沙漏毫無反應，連一粒沙都不肯流動。\n\n"
            "底座刻著一行小字：『它只是容器，不是鑰匙。』\n"
            "輪迴終於停止，但為了尋找掌控時間的真正方法，你決定再次踏上旅程。"
        ),
        "clue": "【彩蛋結局達成】你已通關並救出受困的夥伴們。",
        "exits": {},
        "need_action": None,
        "item": "琉璃沙漏（已失效）",
        "npc": None,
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
    "run": "run", "跑": "run",
    "jump": "jump", "跳": "jump",
}


class HourglassGame:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.stage = 1
        self.loop = 1
        self.bag: list[str] = []
        self.rescued: list[str] = []
        self.acted_stages: set[int] = set()

    def show_scene(self) -> None:
        info = STAGES[self.stage]
        print(f"\n{Color.TITLE}─── 第 {self.stage} / 6 關：{info['name']}（第 {self.loop} 次輪迴）───{Color.RESET}")
        print(f"{Color.STORY}{info['story']}{Color.RESET}")
        print(f"{Color.HINT}線索：{info['clue']}{Color.RESET}")

        extras = []
        if info["item"] and info["item"] not in self.bag:
            extras.append(f"可拾取：{info['item']}（take）")
        if info["npc"] and info["npc"]["name"] not in self.rescued:
            extras.append(f"遇見：{info['npc']['name']}（talk）")
        if extras:
            print(f"{Color.SYS}" + "｜".join(extras) + f"{Color.RESET}")

        if info["exits"]:
            exits_str = " / ".join(info["exits"].keys())
            print(f"{Color.CMD}[指令] walk走 / run跑 / jump跳 / go前進({exits_str}) / talk對話 / take拿 / wait輪迴 / save存檔 / quit退出{Color.RESET}")

    def save_game(self) -> None:
        data = {
            "stage": self.stage,
            "loop": self.loop,
            "bag": self.bag,
            "rescued": self.rescued,
            "acted_stages": sorted(self.acted_stages),
        }
        SAVE_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{Color.SYS}已存檔至 {SAVE_PATH}{Color.RESET}")

    def load_game(self) -> bool:
        if not SAVE_PATH.exists():
            print(f"{Color.HINT}目前沒有存檔紀錄喔。{Color.RESET}")
            return False
        data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
        self.stage = int(data.get("stage", 1))
        self.loop = int(data.get("loop", 1))
        self.bag = list(data.get("bag", []))
        self.rescued = list(data.get("rescued", []))
        self.acted_stages = set(data.get("acted_stages", []))
        print(f"{Color.SYS}讀取存檔成功！{Color.RESET}")
        return True

    def talk_npc(self) -> None:
        npc = STAGES[self.stage]["npc"]
        if not npc:
            print(f"{Color.HINT}這裡目前沒有人可以對話。{Color.RESET}")
            return
        print(f"\n{Color.NPC}【{npc['name']}】{Color.RESET}")
        for line in npc["lines"]:
            print(f"{Color.NPC}{line}{Color.RESET}")
        if npc["name"] not in self.rescued:
            self.rescued.append(npc["name"])
            print(f"{Color.SYS}（你安撫並救出了 {npc['name']}！）{Color.RESET}")

    def handle_go(self, arg: str) -> str:
        info = STAGES[self.stage]
        target = DIR_ALIAS.get(arg.lower(), "forward" if arg == "" else None)
        if target == "forward":
            target = "north" if "north" in info["exits"] else next(iter(info["exits"]))
        if not target or target not in info["exits"]:
            print(f"{Color.HINT}這個方向走不通，試試看別的方向。{Color.RESET}")
            return "continue"

        need = info["need_action"]
        if need and self.stage not in self.acted_stages and target != "south":
            print(f"{Color.HINT}前方機關阻擋，先輸入 {need} 再前進吧！{Color.RESET}")
            return "continue"

        self.stage = info["exits"][target]
        if self.stage == 6 and "琉璃沙漏（已失效）" not in self.bag:
            self.bag.append("琉璃沙漏（已失效）")
        self.show_scene()
        return "ending" if self.stage == 6 else "continue"

    def play_loop(self) -> str:
        self.show_scene()
        if self.stage == 6:
            return self.ending_menu()

        while True:
            try:
                raw = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                return "quit"

            if not raw:
                continue

            parts = raw.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1].strip() if len(parts) > 1 else ""

            if cmd in ("quit", "exit", "退出"):
                return "quit"
            if cmd in ("save", "存檔"):
                self.save_game()
            elif cmd in ("load", "讀檔"):
                if self.load_game():
                    self.show_scene()
            elif cmd in ("look", "看"):
                self.show_scene()
            elif cmd in ("wait", "等"):
                self.loop += 1
                print(f"{Color.SYS}時間重新流轉——進入第 {self.loop} 次輪迴。{Color.RESET}")
                self.show_scene()
            elif cmd in ("talk", "對話"):
                self.talk_npc()
            elif cmd in ("take", "拿"):
                item = STAGES[self.stage]["item"]
                if item and item not in self.bag:
                    self.bag.append(item)
                    print(f"{Color.SYS}取得：{item}{Color.RESET}")
                else:
                    print(f"{Color.HINT}這裡沒有可拿取的物品。{Color.RESET}")
            elif cmd in ACTION_ALIAS:
                mode = ACTION_ALIAS[cmd]
                self.acted_stages.add(self.stage)
                msg = {
                    "walk": "你放輕腳步，穩穩通過了機關。",
                    "run": "你卯足全力衝刺，成功穿過了逆流區！",
                    "jump": "你俐落地起跳，跨過了地板裂縫！",
                }[mode]
                print(f"{Color.SYS}{msg}{Color.RESET}")
            elif cmd in ("go", "move") or cmd in DIR_ALIAS:
                status = self.handle_go(arg if cmd in ("go", "move") else cmd)
                if status == "ending":
                    return self.ending_menu()
            else:
                print(f"{Color.HINT}看不懂這個指令，可參考上方湖水綠的指令列。{Color.RESET}")

    def ending_menu(self) -> str:
        print(f"\n{Color.TITLE}=== 旅程暫告一段落（救出夥伴：{len(self.rescued)} / 3）==={Color.RESET}")
        while True:
            print(f"{Color.CMD}[1] 再玩一遍 [2] 退出遊戲{Color.RESET}")
            choice = input("請選擇 (1/2)：").strip()
            if choice == "1":
                self.reset()
                return "restart"
            if choice == "2":
                return "quit"


def main() -> None:
    game = HourglassGame()
    while True:
        print(f"\n{Color.TITLE}=== 《琉璃沙漏：宅邸輪迴》==={Color.RESET}")
        print(f"{Color.CMD}[1] 進入遊戲 [2] 讀取存檔 [3] 退出遊戲{Color.RESET}")
        choice = input("請選擇 (1/2/3)：").strip()

        if choice == "1":
            game.reset()
            result = game.play_loop()
            while result == "restart":
                result = game.play_loop()
            break
        if choice == "2":
            if game.load_game():
                result = game.play_loop()
                while result == "restart":
                    result = game.play_loop()
                break
        elif choice == "3":
            print("已退出遊戲。")
            break
        else:
            print("請輸入 1、2 或 3。")


if __name__ == "__main__":
    main()
