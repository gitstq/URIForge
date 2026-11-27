<div align="center">

# URIForge

**零依賴 · 離線優先 · 結果確定** 的 RFC 3986 URI/URL 工具箱

[简体中文](README.md) · [繁體中文](README_zh-TW.md) · [English](README_EN.md)

</div>

---

## 🎉 介紹

處理網址時，你是否遇過這些惱人的狀況：`../` 拼接後路徑出錯、大小寫混用讓同一資源被當成兩個、查詢參數順序一變簽章就對不起來，或只是想把絕對網址改寫成相對引用就得翻半天標準？

**URIForge** 正是為了解決這些問題而生。它是一套以 **純 Python 標準庫** 實作的 URI/URL 工具箱，嚴格遵循 [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986)，提供解析、正規化、參考解析、相對化、查詢操作、百分號編解碼與合規檢查。

三個堅持：

- **零依賴**：不需安裝任何第三方套件，`import uriforge` 即可使用。
- **離線優先**：純字串運算，不發出任何網路請求，也不讀取環境狀態。
- **結果確定**：相同輸入永遠得到相同輸出，可直接用於簽章、快取鍵與差異比對。

無論你在做爬蟲去重、API 簽章、靜態網站連結修復，還是替 AI Agent 做網址正規化，它都派得上用場。

## ✨ 特性

- 🧩 **嚴格解析**：依 RFC 3986 Appendix B 拆解 scheme / authority / userinfo / host / port / path / query / fragment，並支援 IPv6 字面常值。
- 🧹 **正規化**：點段消除（§5.2.4）、scheme/host 小寫、預設埠號移除、百分號編碼歸一，讓語法等價的 URI 收斂為同一字串。
- 🔗 **參考解析**：完整實作 §5.2 的 resolve 演算法，並以 RFC 3986 §5.4 全部官方範例作為回歸測試。
- 🔄 **相對化**：`resolve` 的逆運算，可把 Absolute 網址改寫為相對引用，並保持往返一致。
- 🏷️ **有序多值查詢**：保留鍵的順序、重複鍵與空值，支援 `get` / `get_all` / `set` / `add` / `remove`。
- 🔐 **確定性百分號編解碼**：unreserved 字元不編碼，十六進位統一大寫，嚴格模式拒絕非法 `%` 序列。
- ✅ **結構化檢查**：回傳附錯誤碼與位置的問題清單，而非直接拋出例外。
- 🪶 **零依賴單套件**：僅標準庫，Python 3.8+，可打包成 wheel，也能直接把原始碼放進專案。

## 🚀 快速開始

無需安裝依賴，複製即可執行：

```bash
git clone https://github.com/gitstq/URIForge.git
cd URIForge
python3 -m unittest discover -s tests -v   # 28 項測試應全部通過
```

命令列體驗：

```bash
# 解析
python3 -m uriforge.cli parse "http://user@example.com:8080/a/b?q=1#top"

# 正規化（大小寫、預設埠號、點段、百分號一次搞定）
python3 -m uriforge.cli normalize "HTTP://EXAMPLE.COM:80/a/./b/../%7euser"

# 參考解析
python3 -m uriforge.cli resolve "http://a/b/c/d;p?q" "../g"
# => http://a/b/g
```

也可以作為庫使用：

```python
from uriforge import normalize, resolve, Query

normalize("HTTP://EXAMPLE.COM:80/a/./b/../%7euser")
# 'http://example.com/a/~user'

resolve("http://a/b/c/d;p?q", "../../g")
# 'http://a/g'

q = Query.from_string("tag=python&tag=uri")
q.add("tag", "rfc3986").set("page", "2")
q.to_string()  # 'tag=python&tag=uri&tag=rfc3986&page=2'
```

## 📖 使用指南

### 函式庫 API

| 函式 | 說明 |
| --- | --- |
| `parse(uri)` | 解析為不可變的 `URI` 物件，含 `scheme`/`host`/`port`/`path` 等欄位 |
| `recompose(uri)` | 把 `URI` 無損重組為字串（round-trip 保真） |
| `normalize(uri)` | 正規化並回傳字串；各項規則皆可透過關鍵字參數開關 |
| `resolve(base, ref)` | 依 RFC 3986 §5.2 把引用解析為絕對網址 |
| `relativize(base, target)` | 產生相對引用，是 `resolve` 的逆運算 |
| `parse_query(q)` / `build_query(pairs)` | 查詢字串與有序鍵值列表互轉 |
| `Query` | 鏈式操作查詢參數：`get` / `get_all` / `set` / `add` / `remove` |
| `quote(s, safe)` / `unquote(s)` | 百分號編解碼，嚴格模式拒絕非法序列 |
| `validate(uri)` | 回傳 `ValidationResult`，含錯誤碼、訊息與位置 |

完整範例見 [examples/integration.py](examples/integration.py)。

### CLI 指令

```bash
uriforge parse       <uri>                  # 元件拆解，支援 --format json|text
uriforge normalize   <uri>                  # 正規化
uriforge resolve     <base> <reference>     # 參考解析
uriforge relativize  <base> <target>        # 相對化
uriforge query       <query> [--get KEY] [--get-all KEY] [--set K V] [--add K V] [--remove KEY]
uriforge encode      <value> [--safe CHARS] # 編碼
uriforge decode      <value> [--no-strict]  # 解碼
uriforge validate    <uri>                  # 合規檢查
```

所有指令皆支援 `-f json`（預設）與 `-f text` 兩種輸出。

### 設計取捨

- 選擇讓 `Query` 保留重複鍵與順序，而非像 `urllib.parse.parse_qs` 那樣合併成字典——因為簽章驗證與參數重放都依賴原始順序。
- `normalize` 的預設埠號移除只針對 http/https/ftp/ws/wss，避免誤傷自訂協定。
- `validate` 以結構化結果回傳問題，便於在 CI 中批次掃描而不中斷流程。

## 💡 設計迭代

這個專案的目標不是再造一個 URI 解析器，而是在「標準正確」與「工程好用」之間找到一個扎實的平衡點。

**迭代脈絡**

1. **v1.0 · 標準打底**：先把 RFC 3986 的解析、點段消除與 resolve 演算法做對，並把 §5.4 全部官方範例固化為測試——這是正確性的地基。
2. **差異化的工程細節**：
   - 🧠 **保真與歸一分離**：`parse`/`recompose` 保證無損往返，`normalize` 才做語意收斂，兩者互不干擾。
   - 🧠 **有序查詢模型**：針對 API 簽章與參數重放場景，保留重複鍵與順序。
   - 🧠 **確定性優先**：十六進位統一大寫、百分號歸一順序固定，輸出可直接做雜湊比對。
3. **後續路線**：可選支援 URI Template（RFC 6570）、IDNA 網域轉換，以及批次串流檢查 CLI。

**相容性**：僅需 Python 3.8+ 標準庫，無平台相關程式碼，Windows / macOS / Linux 行為一致。

## 📦 打包部署

作為庫整合，三種方式任選：

```bash
# 方式一：本機安裝
pip install .

# 方式二：直接引用原始碼（零安裝）
# 把 uriforge/ 目錄放進專案，然後 from uriforge import ...

# 方式三：建置發行套件
python3 -m pip install build
python3 -m build --sdist --wheel
```

庫類專案不需要獨立 Release 產物，整合範例見 [examples/integration.py](examples/integration.py)。安裝後 `uriforge` 指令即可全域使用。

部署無需服務端、無設定檔、無網路依賴，適合嵌入 CI、Serverless 函式與離線環境。

## 🤝 貢獻

歡迎提交 Issue 與 Pull Request。請先閱讀 [CONTRIBUTING.md](CONTRIBUTING.md)，並遵守：

- 保持零依賴，僅用標準庫；
- 行為變更需補齊單元測試；
- 提交訊息遵循 Angular 規範（`feat:` / `fix:` / `docs:` / `refactor:` / `test:`）；
- 涉及 RFC 行為的改動請註明對應章節。

執行 `make test` 全部通過後再發起 PR。

## 📄 授權

本專案採用 [MIT License](LICENSE)，可自由使用、修改與散佈。

> 本專案為獨立自研實作，僅參考 RFC 3986 標準與公開的產品形態，未使用任何第三方專案的原始碼。
