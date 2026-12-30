#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Append section 23 (mask/shadow/gear battle-screen fix) to design docs. No commit/push."""
import shutil, os, subprocess, time
from datetime import datetime
from docx import Document
from docx.shared import Pt

docs = "/workspace/mumei-prototype/design/combat-blueprint"
backup = os.path.join(docs, "_backup_before_maskfix_s23")
os.makedirs(backup, exist_ok=True)

# Backup current overall + battle blueprint docs
for name in [
    "無銘之途_整體設計_2026-12-25.docx",
    "無銘之途_整體設計_2026-12-25.pdf",
    "無銘之途_整體設計.docx",
    "無銘之途_整體設計.pdf",
    "無銘之途_戰鬥玩法藍圖.docx",
    "無銘之途_戰鬥玩法藍圖.pdf",
    "無銘之途_戰鬥玩法藍圖_v4.docx",
    "無銘之途_戰鬥玩法藍圖_v4.pdf",
]:
    src = os.path.join(docs, name)
    if os.path.exists(src):
        dst = os.path.join(backup, name)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            print("backed up", name)

def add_heading(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    return p

def add_para(doc, text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)
    return p

# ---- Overall design: section 23 ----
path = os.path.join(docs, "無銘之途_整體設計_2026-12-25.docx")
alias = os.path.join(docs, "無銘之途_整體設計.docx")
doc = Document(path)

add_heading(doc, "23　2026-12-28　15:00–16:00 戰鬥畫面遮罩、投影與裝備圖修正")
add_para(doc, "狀態　2026 年 12 月 28 日下午約 3:00 至 4:00（香港時間）。在第 22 節已換上最新戰鬥底板與切圖之後，審閱安裝幀與截圖後再修正。第 01 至 22 節原文保留。今次已接入戰鬥畫面。未 git commit／push。")
add_para(doc, "問題", bold=True)
add_para(doc, "hit_03 白面具浮喺頸上、光頭頭皮缺失；hit_04 面具貼面但頭皮冇咗、邊緣ragged 露出品红；entrance_16 面具仍粉紅半透明，後臂旁有背景碎塊；entrance_10 下巴有紫灰污漬。battle_screen_maskfix.png 曾係空白灰圖（-nographics 擷取失敗）。ui_cast_shadow.png 係軟橢圓，唔似 grid_cells_v4 向左拉長、跟人型嘅投影。裝備圖需確認係 anime item art，而且只畫已擁有物品。")
add_para(doc, "遮罩／透明度（只改 alpha，RGB 不變）", bold=True)
add_para(doc, "四幀皆維持原 RGB，只抬／降 alpha。hit_03：由頭頸殘端種子向頭皮與面具連通抬 alpha，並以水平投影剪走頭頂游離碎塊，唔抬頭後分離碎片。hit_04：同樣由殘端種子還原頭皮，連通面具，清走雲狀碎塊。entrance_16：面具改為不透明（形狀不變），只降後臂旁背景碎塊 alpha。entrance_10：清走下巴紫灰污漬。安裝前全部英雄幀以品红底複查。")
add_para(doc, "地面投影", bold=True)
add_para(doc, "重做 ui_cast_shadow.png：長條、向左延伸、近似人型剪影（腳在圖右、頭尖在圖左），唔再用腳底軟橢圓。GameBootstrap 戰鬥放置改為 shadowOff=(-110,-4)、shadowSize=(480,96)，頭目敵影略大 (510,104)，preserveAspect=false。雙方戰士地面皆顯示長向左投影。")
add_para(doc, "裝備圖與擁有物", bold=True)
add_para(doc, "Assets/Resources/Sprites/gear_*.png 共 22 張，與 mumei-uo-chars/v2/styletest/bag_anime/items_clean 一一對應（anime 物品圖）。Inventory 只遍歷 _progress.Positions（已擁有／已放置），LoadSprite(\"gear_\" + BaseIconKey)。戰鬥擷取用 SeedOwnedGear 種入木刀、護甲、盾、靴與消耗品後，戰前行囊彈層可見對應圖示；空底板格唔再貼樣品裝備。")
add_para(doc, "截圖", bold=True)
add_para(doc, "改用 DISPLAY=:1 批次 Play Mode（唔加 -nographics）重擷 battle_screen_maskfix.png 與 battle_screen_plate.png。畫面有湖岸底板、光頭白面具主角、兜帽劍士、長向左人型投影，以及行囊彈層內已擁有裝備圖。")
add_para(doc, "限制", bold=True)
add_para(doc, "主角仍係光頭、白橢圓面具、黑色內褲底層；唔還原舊著衫 outfit 疊圖，亦唔恢復行囊／換裝／戰報舊掣或舊骰盤。entrance_00–04 若淡出會露背景則維持空幀。未 git commit／push。設計文件修改前備份在 design/combat-blueprint/_backup_before_maskfix_s23/。")

doc.save(path)
shutil.copy2(path, alias)
print("overall docx", path, os.path.getsize(path))

# ---- Battle blueprint: append visual status note to main + v4 ----
note_title = "附錄　2026-12-28　戰鬥畫面視覺現況（遮罩／投影／裝備）"
note_body = (
    "接第 22 節換圖之後：主角切圖維持光頭＋純白橢圓面具（眼孔透空）＋黑色內褲；"
    "受擊／入場問題幀（hit_03、hit_04、entrance_10、entrance_16）已只改 alpha 修好頭皮連通與面具不透明，RGB 不變。"
    "地面投影改為向左拉長人型剪影（ui_cast_shadow），雙方皆用。"
    "裝備欄／行囊只畫玩家已擁有物品，圖示為 items_clean 對應之 gear_* anime 物品圖。"
    "舊指揮台、舊骰盤、行囊／換裝／戰報掣唔顯示。未 git commit／push。"
)

for name in ["無銘之途_戰鬥玩法藍圖.docx", "無銘之途_戰鬥玩法藍圖_v4.docx"]:
    bp = os.path.join(docs, name)
    if not os.path.exists(bp):
        print("skip missing", name)
        continue
    bdoc = Document(bp)
    # avoid duplicate append if re-run
    texts = [p.text.strip() for p in bdoc.paragraphs]
    if any(note_title in t for t in texts):
        print("already has note", name)
        continue
    add_heading(bdoc, note_title)
    add_para(bdoc, note_body)
    bdoc.save(bp)
    print("battle docx", name, os.path.getsize(bp))

# ---- PDF via LibreOffice ----
out_pdf_dir = docs
targets = [
    "無銘之途_整體設計_2026-12-25.docx",
    "無銘之途_戰鬥玩法藍圖.docx",
    "無銘之途_戰鬥玩法藍圖_v4.docx",
]
for name in targets:
    src = os.path.join(docs, name)
    cmd = [
        "libreoffice", "--headless", "--convert-to", "pdf",
        "--outdir", out_pdf_dir, src,
    ]
    print("convert", name, "...")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    print("rc", r.returncode, (r.stdout or "")[-200:], (r.stderr or "")[-200:])

# sync aliases
shutil.copy2(os.path.join(docs, "無銘之途_整體設計_2026-12-25.pdf"),
             os.path.join(docs, "無銘之途_整體設計.pdf"))
print("alias pdf synced")
for f in [
    "無銘之途_整體設計_2026-12-25.docx",
    "無銘之途_整體設計_2026-12-25.pdf",
    "無銘之途_整體設計.docx",
    "無銘之途_整體設計.pdf",
    "無銘之途_戰鬥玩法藍圖.docx",
    "無銘之途_戰鬥玩法藍圖.pdf",
    "無銘之途_戰鬥玩法藍圖_v4.docx",
    "無銘之途_戰鬥玩法藍圖_v4.pdf",
]:
    p = os.path.join(docs, f)
    if os.path.exists(p):
        print(f, os.path.getsize(p), time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))))
