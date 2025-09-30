# Markdown to PDF/Word Converter

一个支持中文的Markdown转PDF/Word工具，特别优化了OpenAPI文档格式。

## 功能特性

- ✅ **完美中文支持** - 自动检测并使用系统中文字体
- ✅ **双格式输出** - 支持PDF和Word(DOCX)两种输出格式
- ✅ **OpenAPI格式优化** - 专门针对API文档进行样式优化
- ✅ **丰富的格式支持** - 支持表格、代码块、列表、引用等
- ✅ **图形化界面** - 简单易用的GUI界面
- ✅ **多种样式主题** - 提供多种PDF样式选择
- ✅ **批量转换** - 支持同时转换多个文件

## 安装要求

- Python 3.7+
- Windows 系统（已针对Windows优化）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行程序

```bash
python main.py
```

### 3. 使用步骤

1. 点击"浏览"按钮选择Markdown文件
2. 选择输出格式（PDF或Word）
3. 选择样式主题和页面大小（仅PDF）
4. 点击"开始转换"
5. 文件将保存在与源文件相同的目录中

## 打包为可执行文件

### 安装打包工具

```bash
pip install pyinstaller
```

### 快速打包步骤

1. **安装PyInstaller**（如果尚未安装）:
```bash
pip install pyinstaller
```

2. **执行打包命令**:
```bash
pyinstaller --onefile --windowed --name "MD2PDF-Converter" main.py
```

3. **查找生成的可执行文件**:
- 文件位置: `dist/MD2PDF-Converter.exe`
- 文件大小: 约35MB
- 可在任何Windows系统上运行（无需Python环境）

### 打包选项说明

#### 基本命令（推荐）:
```bash
pyinstaller --onefile --windowed --name "MD2PDF-Converter" main.py
```

#### 其他选项:
```bash
# 目录打包（生成文件夹）
pyinstaller --windowed --name "MD2PDF-Converter" main.py

# 带图标的打包（需要app.ico文件）
pyinstaller --onefile --windowed --name "MD2PDF-Converter" --icon=app.ico main.py

# 添加隐藏导入（解决导入问题）
pyinstaller --onefile --windowed --hidden-import=simple_converter --name "MD2PDF-Converter" main.py
```

- `--onefile`: 打包成单个exe文件
- `--windowed`: 隐藏控制台窗口（GUI应用推荐）
- `--name`: 指定生成的exe文件名
- `--icon`: 指定应用图标（可选，需要.ico文件）
- `--add-data`: 添加额外的数据文件（如果需要）

### 完整打包配置

如需更精细的控制，可以先生成spec文件：

```bash
pyi-makespec --onefile --windowed main.py
```

然后编辑生成的 `main.spec` 文件，添加必要的配置：

```python
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=['simple_converter'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='MD2PDF-Converter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='app.ico'  # 只在有图标文件时启用
)
```

最后执行打包：

```bash
pyinstaller main.spec
```

### 打包注意事项

1. **字体支持**: 确保目标系统有中文字体，或将字体文件打包进exe
2. **文件大小**: 单文件打包会比较大（约100-200MB），但便于分发
3. **启动速度**: 单文件打包的启动速度会稍慢，因为需要解压临时文件
4. **杀毒软件**: 打包的exe可能被误报，需要添加信任

### 常见问题解决

#### 问题1: FileNotFoundError: Icon input file not found
**解决方案**: 移除`--icon`参数或确保图标文件存在
```bash
# 正确命令（不使用图标）
pyinstaller --onefile --windowed --name "MD2PDF-Converter" main.py
```

#### 问题2: 模块导入错误
**解决方案**: 添加隐藏导入
```bash
pyinstaller --onefile --windowed --hidden-import=simple_converter --name "MD2PDF-Converter" main.py
```

#### 问题3: 中文字体显示问题
**解决方案**: 确保目标系统安装了微软雅黑或其他中文字体

### 分发建议

- 测试打包后的exe在干净系统上的运行情况
- 提供安装说明，包括可能需要的运行时环境
- 考虑制作安装包（如使用NSIS或Inno Setup）

## 版本控制

### Git初始化

```bash
# 初始化Git仓库
git init

# 添加文件
git add .

# 提交初始版本
git commit -m "Initial commit: MD2PDF Converter v1.2.0"
```

### .gitignore说明

项目包含完整的`.gitignore`文件，忽略以下内容：
- Python编译文件（`__pycache__/`, `*.pyc`）
- 打包文件（`build/`, `dist/`, `*.spec`）
- IDE配置文件（`.vscode/`, `.idea/`）
- 临时文件和测试文件
- 系统生成文件（`.DS_Store`, `Thumbs.db`）

## 支持的格式

### Markdown元素
- 标题 (H1-H6)
- 段落文本
- **粗体** 和 *斜体*
- `内联代码`
- 代码块 (支持语法高亮标识)
- 表格
- 有序和无序列表
- 引用块
- 链接

### OpenAPI特殊格式
- HTTP方法标识 (`GET /api/users`)
- 状态码格式 (200 OK, 404 Not Found)
- API参数表格
- JSON代码示例

## 样式主题

### GitHub风格 (默认)
- 清晰的标题层次
- 表格斑马纹效果
- 代码块灰色背景

### 专业风格
- 商务风格配色
- 蓝绿色主题
- 适合正式文档

### 简约风格
- 极简设计
- 黑白配色
- 突出内容本身

## 文件结构

```
md2pdf/
├── .gitignore              # Git忽略文件配置
├── main.py                 # 主程序GUI界面
├── simple_converter.py     # 核心转换逻辑
├── requirements.txt        # 依赖包列表
├── sample_api.md          # 示例API文档
└── README.md              # 说明文档
```

## API使用

### 编程接口

```python
from simple_converter import SimpleMarkdownToPDFConverter

# 创建转换器实例
converter = SimpleMarkdownToPDFConverter()

# 转换为PDF
success = converter.convert(
    input_path="document.md",
    output_path="document.pdf",
    css_style="github",    # 样式: github/professional/minimal/default
    page_size="A4",        # 页面: A4/A3/Letter
    output_format="pdf",   # 格式: pdf/word
    log_callback=print     # 日志回调函数
)

# 转换为Word
success = converter.convert(
    input_path="document.md",
    output_path="document.docx",
    output_format="word",
    log_callback=print
)

if success:
    print("转换成功!")
else:
    print("转换失败!")
```

### 批量转换

```python
# 批量转换目录中的所有.md文件
converter.batch_convert(
    input_dir="./docs",
    output_dir="./pdf_output",
    css_style="professional"
)
```

## 中文字体支持

程序会自动检测并使用以下中文字体（按优先级）：

1. 微软雅黑 (msyh.ttc)
2. 黑体 (simhei.ttf)
3. 宋体 (simsun.ttc)

如果系统中没有中文字体，将使用Helvetica作为备用字体。

## 故障排除

### 常见问题

**Q: PDF中中文显示为方块？**
A: 请确保系统中安装了中文字体，程序会自动检测微软雅黑、黑体或宋体。

**Q: 代码块格式不正确？**
A: 请使用标准的Markdown代码块格式：
```
\`\`\`python
print("Hello World")
\`\`\`
```

**Q: 表格显示异常？**
A: 确保表格使用标准Markdown格式，包含表头分隔行：
```
| 列1 | 列2 |
|-----|-----|
| 数据1 | 数据2 |
```

**Q: 程序启动失败？**
A: 请检查Python版本是否为3.7+，并确保所有依赖包都已正确安装。

### 日志分析

程序提供详细的转换日志，包括：
- 文件读取状态
- 内容预处理信息
- HTML转换进度
- PDF生成结果
- 错误详情

## 技术架构

### 核心组件

1. **Markdown解析器** - 使用Python-Markdown库解析MD文件
2. **HTML处理器** - 使用BeautifulSoup解析HTML结构
3. **PDF生成器** - 使用ReportLab生成高质量PDF
4. **字体管理器** - 自动检测和配置中文字体
5. **GUI界面** - 基于Tkinter的用户友好界面

### 转换流程

```
Markdown文件 → 预处理 → HTML解析 → 结构化数据 → PDF生成
```

## 许可证

MIT License

## 更新日志

### v1.0.0
- 初始版本发布
- 支持基本Markdown到PDF转换
- 添加中文字体支持
- 实现GUI界面

### v1.2.0 - New Word Support
- 新增 Word (DOCX) 输出格式支持
- 优化 GUI 界面，增加输出格式选择
- 增强 API 接口，支持多格式输出
- Word 文档专业样式优化
- 完善中文字体支持

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件到项目维护者

---

**享受高质量的Markdown转PDF体验！** 📚➡️📄