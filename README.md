# 地藏菩薩本願經 誦讀工具

**線上使用：<https://awdrrawd.github.io/Chanting-Sutras/>**

純靜態網頁，可直接用 GitHub Pages 部署。

## 語音與自動下載（使用前請知悉）
- 支援 WebGPU 的裝置，**開啟網頁後會自動在背景下載**中文語音模型（Kokoro-82M v1.1-zh），大小約 150–350 MB（估計值，手機版較小）。
- 模型來自 Hugging Face，程式庫來自 jsDelivr。下載後由瀏覽器快取；清除網站資料或空間不足時會重新下載。
- 語音在您的裝置上生成，經文不會送到語音伺服器。
- 瀏覽器回報「節省流量」或「行動網路」時不下載；**部分瀏覽器（例如 iPhone Safari）不提供此資訊，仍會下載**，建議在 Wi-Fi 下首次開啟。
- 下載完成前、或裝置不支援時，使用系統內建語音。

## 已知限制
- 本機生成語音的逐字染色是依聲音波形估算，並非精確時間。
- 較舊的手機可能生成緩慢或記憶體不足。
- 音調設定只對系統語音有效。
- 標點為程式重標，仍需校對。

## 換經文
每部經放在 `sutras/<名稱>/`，PDF（原文、拼音、注音）放在 `pdf/`。新增經文時建立資料夾，編輯 `sutra.txt`（第一行 `@經名`，`#` 大標、`##` 品名、行首 `|` 為獨立偈句），然後：

    pip install pypinyin opencc-python-reimplemented
    python build.py 名稱
    pip install playwright pypdf && playwright install chromium
    python make_pdf.py 名稱

網址加上 `?s=名稱` 即可開啟該經文，預設為 `dizang`。

## 本機測試
需透過網頁伺服器開啟：`python -m http.server`，再瀏覽 http://localhost:8000

## 授權
Kokoro 模型與 [@uzen/kokoro-js](https://github.com/uzen-zone/kokoro-js) 採 Apache-2.0。
