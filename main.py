import json
import csv
from pathlib import Path
from collections import defaultdict

# 入力・出力設定
phase = "Plagioclase"
base_dir = Path("out")
output_dir = Path("csv")
output_dir.mkdir(exist_ok=True)

# data[key][pressure][temperature] = value
data = defaultdict(lambda: defaultdict(dict))

pressures = set()
temperatures = set()

# データ読み込み
for p_dir in base_dir.iterdir():
    if not p_dir.is_dir():
        continue

    pressure = int(p_dir.name)  # "00100" -> 100
    pressures.add(pressure)

    for json_file in p_dir.glob("*.json"):
        temperature = int(json_file.stem)  # "0800" -> 800
        temperatures.add(temperature)

        with open(json_file, "r") as f:
            js = json.load(f)

        system = js.get(phase, {})
        for key, value in system.items():
            data[key][pressure][temperature] = value

# ソート
pressures = sorted(pressures)
temperatures = sorted(temperatures)

# CSV 出力
for key, key_data in data.items():
    csv_path = output_dir / f"{phase}_{key}.csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)

        # ヘッダ
        writer.writerow(["Pressure"] + temperatures)

        # 各圧力行
        for p in pressures:
            row = [p]
            for t in temperatures:
                row.append(key_data.get(p, {}).get(t, ""))
            writer.writerow(row)

    print(f"Written: {csv_path}")
