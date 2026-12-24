"""アプリのページの「聞いてみる」の音声（public/audio/*.m4a）と、文・読み始めの時刻（src/data/samples.json）を作る。
Windows だけ（各アプリの音声が D:\\Claude_code にある）。語やセリフを替えたときだけ流す： python -X utf8 scripts/make-samples.py
音声はアプリに入っているものをそのまま。クリップの前後の無音を切り、アプリの聞き方と同じ順・間でつなぐ。
ぷくの hp1・hp2 だけは HP 用に作ったもの（アプリと同じ声の設定。scripts/puku-hp/*.wav）。"""
import json, pathlib, subprocess
import numpy as np

SITE = pathlib.Path(__file__).resolve().parent.parent
CC = pathlib.Path(r"D:\Claude_code")
SR = 48000
PAD, JOIN = 0.05, 0.12  # クリップの前後に残す無音／解説の中の日本語と英語のつなぎ（秒）
(SITE / "public/audio").mkdir(parents=True, exist_ok=True)


def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32)
    h = SR // 200
    e = np.sqrt((y[: len(y) // h * h].reshape(-1, h) ** 2).mean(1))
    on = np.where(e > e.max() * 0.004)[0]
    pad = int(PAD * SR)
    return y[max(0, on[0] * h - pad): (on[-1] + 1) * h + pad]


def save(name, y):
    out = SITE / "public/audio" / f"{name}.m4a"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "80k",
                    "-map_metadata", "-1", "-movflags", "+faststart", str(out)], input=y.astype(np.float32).tobytes(), check=True)
    return f"/audio/{name}.m4a", round(len(y) / SR, 2), out.stat().st_size


def card(bundle, name, title, x, steps):
    parts, lines, t = [], [], 0.0
    for el, label, lang, pause in steps:
        ys = []
        for i, c in enumerate(x["clips"][el]):
            if i:
                ys.append(np.zeros(int(JOIN * SR), np.float32))
            ys.append(load(bundle / c["path"]))
        y = np.concatenate(ys)
        lines.append(dict(label=label, text=x["headword" if el == "word" else el], lang=lang, at=round(t, 2)))
        parts += [y, np.zeros(int(pause * SR), np.float32)]
        t += len(y) / SR + pause
    src, sec, size = save(name, np.concatenate(parts[:-1]))
    print(name, sec, "s", size, "B")
    return dict(title=title, src=src, sec=sec, lines=lines)


def one(name, title, text, p):
    src, sec, size = save(name, load(p))
    print(name, sec, "s", size, "B")
    return dict(title=title, src=src, sec=sec, lines=[dict(text=text, lang="ja", at=0)])


W, E = CC / "mimitan/app/assets/bundle", CC / "nagara-eikaiwa/app/assets/bundle"
words = {x["id"]: x for x in json.load(open(W / "words.json", encoding="utf-8"))}
phrases = {x["id"]: x for x in json.load(open(E / "phrases.json", encoding="utf-8"))}
WS = [("word", "単語", "en", .8), ("meaning_ja", "意味", "ja", .8), ("sentence_en", "例文", "en", 1.0), ("sentence_ja", "訳", "ja", .8), ("note_ja", "解説", "ja", .6)]
PS = [("en", "英文", "en", .8), ("ja", "訳", "ja", .8), ("reply_en", "返し", "en", .8), ("reply_ja", "返しの訳", "ja", .8), ("note_ja", "解説", "ja", .5)]
for x in [words["tsl-0007"], words["tsl-0020"], phrases["d17-005"], phrases["b15-002"]]:
    assert x["is_free"], x["id"]

A = CC / "Aorist/app/assets/voice/puku"
puku = {l["audio"].removesuffix("_tmp"): l for l in json.load(open(CC / "Aorist/app/assets/lines/lines.json", encoding="utf-8"))["lines"]}
def app_line(i, name, title):
    return one(name, title, puku[i]["text"], A / f"{puku[i]['audio']}.m4a")

data = {
    "nagara-eitango": [card(W, "eitango-reservation", "reservation", words["tsl-0007"], WS), card(W, "eitango-brochure", "brochure", words["tsl-0020"], WS)],
    "nagara-eikaiwa": [card(E, "eikaiwa-daily", "日常：待ち合わせ", phrases["d17-005"], PS), card(E, "eikaiwa-business", "ビジネス：帰りぎわ", phrases["b15-002"], PS)],
    "aorist": [
        one("puku-hp1", "はじめまして", "ねえ、見てるだけ？やること、あるんじゃないの？", SITE / "scripts/puku-hp/hp1.wav"),
        one("puku-hp2", "このページで", "そのタブ、いつから開きっぱなし？", SITE / "scripts/puku-hp/hp2.wav"),
        app_line("puku.overdue.yurume.04", "puku-yurume04", "期限切れ・ゆるめ"),
        app_line("puku.overdue.futsu.02", "puku-futsu", "期限切れ・ふつう"),
        app_line("puku.overdue.oni.01", "puku-oni", "期限切れ・鬼"),
        app_line("puku.reply_atode.oni.02", "puku-atode", "「あとで」と言うと"),
    ],
}
json.dump(data, open(SITE / "src/data/samples.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=2)
