#!/usr/bin/env bash
set -euo pipefail

# ===== 入力ポイント（ここだけ編集でOK） =====
WORKDIR="${1:-}"

# ===== 実行時入力 =====
if [ -z "${WORKDIR}" ]; then
  read -r -p "作業フォルダのフルパスを入力（例: /path/to/Vina/1) : " WORKDIR
fi

# ===== 本処理 =====
cd "$WORKDIR"

# Ligand フォルダ作成
mkdir -p Ligand

# SMILES.txt 存在チェック
if [ ! -f SMILES.txt ]; then
  echo "ERROR: ${WORKDIR}/SMILES.txt が見つかりません。" >&2
  exit 1
fi

echo "SMILES を PDBQT へ変換中..."
# 空行と # で始まる行はスキップ
i=0
while IFS= read -r line; do
  # 前後空白を除去
  smiles="$(echo "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
  # 空行・コメント行スキップ
  if [ -z "$smiles" ] || [[ "$smiles" =~ ^# ]]; then
    continue
  fi
  i=$((i+1))
  out="Ligand/${i}.pdbqt"
  echo "  [$i] -> $out"
  # Open Babel: SMILES（インライン）→ PDBQT（3D生成）
  obabel -:"$smiles" -opdbqt -O "$out" --gen3d >/dev/null
done < SMILES.txt

echo "完了: ${i} 個の PDBQT を Ligand/ に作成しました。"
