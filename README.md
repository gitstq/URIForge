<div align="center">

# URIForge

**零依赖 · 离线优先 · 结果确定** 的 RFC 3986 URI/URL 工具箱

[简体中文](README.md) · [繁體中文](README_zh-TW.md) · [English](README_EN.md)

</div>

---

## 🎉 介绍

在处理 URL 时，你有没有遇到过这些头疼事：`../` 拼错了路径、大小写混用导致同一资源被当成两个、查询参数顺序一变签名就对不上、或者仅仅想把一个绝对地址改写成相对地址却要翻半天标准？

**URIForge** 就是为这些问题准备的。它是一套用 **纯 Python 标准库** 写成的 URI/URL 工具箱，严格遵循 [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986)，提供解析、规范化、参考解析、相对化、查询操作、百分号编解码与合规校验。

它的三个坚持：

- **零依赖**：不装任何第三方包，`import uriforge` 就能用。
- **离线优先**：纯字符串运算，不发起任何网络请求，也不读取环境状态。
- **结果确定**：同样的输入永远得到同样的输出，可直接用于签名、缓存键与差异比对。

无论你在做爬虫去重、API 签名、静态站点链接修复，还是给 AI Agent 做 URL 归一化，它都能派上用场。

## ✨ 特性

- 🧩 **严格解析**：按 RFC 3986 Appendix B 拆出 scheme / authority / userinfo / host / port / path / query / fragment，并支持 IPv6 字面量。
- 🧹 **规范化**：点段消除（§5.2.4）、scheme/host 小写、默认端口剥离、百分号编码归一，规范化后语义等价的 URI 收敛为同一字符串。
- 🔗 **参考解析**：完整实现 §5.2 的 resolve 算法，内置 RFC 3986 §5.4 全部官方样例作为回归测试。
- 🔄 **相对化**：`resolve` 的逆运算，可把绝对地址改写为相对引用，并保持往返一致。
- 🏷️ **有序多值查询**：保留键的顺序、重复键与空值，支持 `get` / `get_all` / `set` / `add` / `remove`。
- 🔐 **确定性百分号编解码**：unreserved 字符不编码，十六进制统一大写，严格模式拒绝非法 `%` 序列。
- ✅ **结构化校验**：返回带错误码与位置的Issue列表，而不是简单地抛异常。
- 🪶 **零依赖单包**：仅标准库，Python 3.8+，可打包成 wheel，也可直接把源码放进项目。

## 🚀 快速开始

无需安装依赖，克隆即可运行：

```bash
git clone https://github.com/gitstq/URIForge.git
cd URIForge
python3 -m unittest discover -s tests -v   # 28 项测试应全部通过
```

命令行体验：

```bash
# 解析
python3 -m uriforge.cli parse "http://user@example.com:8080/a/b?q=1#top"

# 规范化（大小写、默认端口、点段、百分号一次搞定）
python3 -m uriforge.cli normalize "HTTP://EXAMPLE.COM:80/a/./b/../%7euser"

# 参考解析
python3 -m uriforge.cli resolve "http://a/b/c/d;p?q" "../g"
# => http://a/b/g
```

也可以作为库使用：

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

### 库 API

| 函数 | 说明 |
| --- | --- |
| `parse(uri)` | 解析为不可变的 `URI` 对象，含 `scheme`/`host`/`port`/`path` 等字段 |
| `recompose(uri)` | 把 `URI` 无损重组为字符串（round-trip 保真） |
| `normalize(uri)` | 规范化，返回字符串；各归一规则均可通过关键字参数开关 |
| `resolve(base, ref)` | 按 RFC 3986 §5.2 把引用解析为绝对地址 |
| `relativize(base, target)` | 生成相对引用，是 `resolve` 的逆运算 |
| `parse_query(q)` / `build_query(pairs)` | 查询字符串与有序键值列表互转 |
| `Query` | 链式操作查询参数：`get` / `get_all` / `set` / `add` / `remove` |
| `quote(s, safe)` / `unquote(s)` | 百分号编解码，严格模式拒绝非法序列 |
| `validate(uri)` | 返回 `ValidationResult`，含错误码、消息与位置 |

完整示例见 [examples/integration.py](examples/integration.py)。

### CLI 命令

```bash
uriforge parse       <uri>                  # 组件拆解，支持 --format json|text
uriforge normalize   <uri>                  # 规范化
uriforge resolve     <base> <reference>     # 参考解析
uriforge relativize  <base> <target>        # 相对化
uriforge query       <query> [--get KEY] [--get-all KEY] [--set K V] [--add K V] [--remove KEY]
uriforge encode      <value> [--safe CHARS] # 编码
uriforge decode      <value> [--no-strict]  # 解码
uriforge validate    <uri>                  # 合规校验
```

所有命令均支持 `-f json`（默认）与 `-f text` 两种输出。

### 设计取舍

- 选择 `Query` 保留重复键与顺序，而不是像 `urllib.parse.parse_qs` 那样合并成字典——因为签名校验与参数重放都依赖原始顺序。
- `normalize` 的默认端口剥离只针对 http/https/ftp/ws/wss，避免误伤自定义协议。
- `validate` 以结构化结果返回问题，便于在 CI 中批量扫描而不中断流程。

## 💡 设计迭代

这个项目的目标不是再造一个 URI 解析器，而是在「标准正确」与「工程好用」之间找一个扎实的平衡点。

**迭代脉络**

1. **v1.0 · 标准打底**：先把 RFC 3986 的解析、点段消除与 resolve 算法做对，并把 §5.4 的全部官方样例固化为测试——这是正确性的地基。
2. **差异化的工程细节**：
   - 🧠 **保真与归一分离**：`parse`/`recompose` 保证无损往返，`normalize` 才做语义收敛，两者互不干扰。
   - 🧠 **有序查询模型**：针对 API 签名和参数重放场景，保留重复键与顺序。
   - 🧠 **确定性优先**：十六进制统一大写、百分号归一顺序固定，输出可直接做哈希比对。
3. **后续路线**：可选支持 URI Template（RFC 6570）、IDNA 域名转换、以及批量流式校验 CLI。

**兼容性**：仅需 Python 3.8+ 标准库，无平台相关代码，Windows / macOS / Linux 行为一致。

## 📦 打包部署

作为库集成，三种方式任选：

```bash
# 方式一：本地安装
pip install .

# 方式二：直接引用源码（零安装）
# 把 uriforge/ 目录放进项目，然后 from uriforge import ...

# 方式三：构建分发包
python3 -m pip install build
python3 -m build --sdist --wheel
```

库类项目不需要独立 Release 产物，集成示例见 [examples/integration.py](examples/integration.py)。安装后命令 `uriforge` 即可全局使用。

部署无服务端、无配置文件、无网络依赖，适合嵌入 CI、Serverless 函数与离线环境。

## 🤝 贡献

欢迎提交 Issue 与 Pull Request。请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，并遵守：

- 保持零依赖，仅用标准库；
- 行为变更需补齐单元测试；
- 提交信息遵循 Angular 规范（`feat:` / `fix:` / `docs:` / `refactor:` / `test:`）；
- 涉及 RFC 行为的改动请注明对应章节。

运行 `make test` 全部通过后再发起 PR。

## 📄 协议

本项目采用 [MIT License](LICENSE)，可自由使用、修改与分发。

> 本项目为独立自研实现，仅参考 RFC 3986 标准与公开的产品形态，未使用任何第三方项目的源代码。
