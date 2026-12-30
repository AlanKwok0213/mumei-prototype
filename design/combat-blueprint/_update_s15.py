#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import shutil, os
from datetime import datetime
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_BREAK

docs = "/workspace/mumei-prototype/design/combat-blueprint"
backup = "/workspace/mumei-prototype/design/combat-blueprint/_backup_2026-12-27_anim_uo"
os.makedirs(backup, exist_ok=True)

# Ensure backup of current (may already exist from earlier)
for name in ["無銘之途_整體設計_2026-12-25.docx", "無銘之途_整體設計_2026-12-25.pdf"]:
    src = os.path.join(docs, name)
    dst = os.path.join(backup, name)
    if os.path.exists(src) and not os.path.exists(dst + ".pre15"):
        # keep original backup; also snapshot current before section 15
        shutil.copy2(src, dst.replace('.docx','_before_s15.docx') if name.endswith('.docx') else dst.replace('.pdf','_before_s15.pdf'))

path = os.path.join(docs, "無銘之途_整體設計_2026-12-25.docx")
alias = os.path.join(docs, "無銘之途_整體設計.docx")
doc = Document(path)

def add_heading(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    return p

def add_para(text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    return p

add_heading("15　2026-12-27　聖獸之王動畫參考與紙娃娃底層")
add_para("狀態　2026 年 12 月 27 日下午 4:28 起（香港時間）語音通話及後續澄清。第 01 至 14 節原文全部保留。本節只記錄設計決定與動畫草稿方向，動畫草稿未放入遊戲，亦未提交版本庫。")
add_para("聖獸之王角色動畫參考", bold=True)
add_para("4:28　同意第 14 節所述下一步（製作入場、攻擊、受擊、受傷狀態等動畫），並要求動畫參考《聖獸之王》（Unicorn Overlord／Vanillaware）的角色動畫。美術方向維持官方 Vanillaware／聖獸之王插畫：細線、柔和塗抹、纖細比例；不要寫實、不要 Darkest Dungeon 墨線、不要粗描邊賽璐璐。不要複製官方角色。")
add_para("健全動畫底層（紙娃娃）", bold=True)
add_para("開局底層為光頭，方便之後疊加玩家可選的頭髮。身體其餘部分不穿衣物：全身什麼都沒有，只保留白色裂痕全罩面具。面具為角色必備，不是裝備；整體形狀與質感要再調整得更優雅、貼合頭部，帶細緻裂痕，不要空白橢圓塊或不合頭的厚板。")
add_para("鎖鏈裝備對應", bold=True)
add_para("頸部鎖鏈／項圈＝頭部裝備（頭盔欄）。手腕鎖鏈＝手套欄。腳腕鎖鏈＝鞋欄。三者都是裝備層，不焗進底層身體。頭髮、衣物／內衣亦為之後分層。")
add_para("草稿位置與限制", bold=True)
add_para("可審閱草稿放在專案外目錄 mumei-uo-chars/v2/styletest/animations_uo/（clip_*_base、contact_sheet_base、NOTES_animations_uo.md）。舊著衫稿備份於同目錄 _backup_clothed_tunic/。未接入 Unity，未 git commit／push。")
add_para("待確認（沿用第 14 節）", bold=True)
add_para("換裝會否改變握持或移動動畫：仍未決定，僅作開放問題。")

doc.save(path)
shutil.copy2(path, alias)
print("docx saved", path, os.path.getsize(path))
print("alias", alias, os.path.getsize(alias))
