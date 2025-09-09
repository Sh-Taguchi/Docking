#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import matplotlib.pyplot as plt

def ask_workdir() -> str:
    wd = input("作業フォルダのフルパスを入力（空Enterでカレント）: ").strip()
    if not wd:
        wd = os.getcwd()
    return os.path.abspath(wd)

def list_log_files(workdir):
    res_dir = os.path.join(workdir, "Res")
    if not os.path.isdir(res_dir):
        raise FileNotFoundError(f"{res_dir} がありません。")

    logs = []
    for fn in os.listdir(res_dir):
        if fn.endswith("_log.txt"):
            head = fn.split("_", 1)[0]
            if head.isdigit():
                logs.append((int(head), os.path.join(res_dir, fn)))
    logs.sort(key=lambda x: x[0])

    if not logs:
        raise FileNotFoundError(f"{res_dir} に *_log.txt が見つかりません。")
    return logs

def read_names_from_file(workdir, N):
    names = [f"name_{i+1}" for i in range(N)]
    path = os.path.join(workdir, "Ligand.txt")
    if not os.path.isfile(path):
        return names

    i = 0
    name = ""
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            L = list(map(str, line.split()))
            if len(L) >= 4:
                name = L[1]
            if i < N:
                names[i] = name
                i += 1
            else:
                break
    return names

def collect_results(workdir):
    logs = list_log_files(workdir)
    N = len(logs)

    # ご指定の Res 定義
    Res = [[i, "", []] for i in range(N)]  # i は 0..N-1

    # Ligand.txt を反映
    names = read_names_from_file(workdir, N)
    for i in range(N):
        Res[i][1] = names[i]

    # 各 log.txt を読み、47〜51 行目の第 2 列を追加
    for i, (_, path) in enumerate(logs):
        n = 0
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                n += 1
                if 47 <= n <= 51:
                    try:
                        Res[i][2].append(-1 * list(map(float, line.split()))[1])
                    except Exception:
                        Res[i][2].append(float("nan"))
        # 5 本揃っていない場合は NaN 埋め、超過は切る
        while len(Res[i][2]) < 5:
            Res[i][2].append(float("nan"))
        Res[i][2] = Res[i][2][:5]

    return Res

def plot_bars(workdir: str, Res_list):
    N = len(Res_list)
    names = [row[1] for row in Res_list]
    scores = [row[2] for row in Res_list]

    title = input("title: ").strip()

    fig_w = max(8.0, N * 1.2)
    fig_h = 6.0

    x_base = list(range(N))
    width = 0.14
    offsets = [-2*width, -1*width, 0.0, 1*width, 2*width]
    labels_5 = ["1st", "2nd", "3rd", "4th", "5th"]

    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = plt.gca()

    for k in range(5):
        heights = [scores[i][k] for i in range(N)]
        xs = [x_base[i] + offsets[k] for i in range(N)]
        ax.bar(xs, heights, width, label=labels_5[k])

    ax.set_title(title)
    ax.set_ylabel("SCORE")
    ax.set_xlabel("Compound")
    ax.set_xticks(x_base)
    ax.set_xticklabels(names, rotation=45, ha="right")
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.5)

    fig.tight_layout()
    out_name = f"{os.path.basename(os.path.normpath(workdir))}_res.png"
    out_path = os.path.join(workdir, out_name)
    plt.savefig(out_path, dpi=300)
    print(f"図を保存: {out_path}")

def main():
    workdir = ask_workdir()
    Res_list = collect_results(workdir)
    plot_bars(workdir, Res_list)

if __name__ == "__main__":
    main()
