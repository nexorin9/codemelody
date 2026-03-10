# CodeMelody

一个双重语义的语言，既是有效的音乐记谱法（MusicXML），又是可执行的 Python 代码。用户可以创建同时作为 playable music scores 和 functional programs 的作品。

## 简介

CodeMelody 将编程语言与音乐理论结合，通过 AST 解析将代码结构映射为 musical parameters：

- **函数名** → MIDI 音符值
- **参数数量** → 乐器选择
- **代码复杂度** → 节奏密度
- **运算符** → 音程关系

## 安装

```bash
pip install -e .
```

### 依赖

- music21>=9.0
- lxml>=2.0
- click>=8.0
- pytest>=7.0

## 使用方法

### 命令行工具

```bash
# 解析 Python 文件并输出 MusicXML
codemelody parse <file.py>

# 生成双重格式文件
codemelody generate <input> -o <output>

# 执行代码部分
codemelody execute <file.py>

# 播放音乐部分
codemelody play <file.py>
```

## 示例

参考 `examples/` 目录中的示例文件：

- `fibonacci.py` - 斐波那契序列的音乐映射
- `recursion_harmony.py` - 递归函数生成琶音
- `classical_oscillator.py` - 调和振荡器的音乐输出

## 架构

```
codemelody/
├── src/
│   ├── __init__.py      # 包初始化
│   ├── parser.py        # AST 解析模块
│   ├── mappings.py      # 映射规则定义
│   ├── music_generator.py  # MusicXML 生成器
│   ├── interpreter.py   # 双重语义解释器
│   └── cli.py           # 命令行接口
├── tests/
│   ├── test_parser.py
│   ├── test_mappings.py
│   └── test_music_generator.py
├── examples/            # 示例文件
└── docs/                # 文档
```

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

---

## 故障排除

### 常见问题

**Q: `ModuleNotFoundError: No module named 'music21'`**

A: 请确保已安装依赖：
```bash
pip install -r requirements.txt
```

**Q: `File not found` 错误**

A: 检查文件路径是否正确，使用绝对路径或从项目根目录运行命令。

**Q: 音乐生成失败但代码解析成功**

A: 这是正常现象。某些复杂的 Python 代码可能无法映射到有效的 MusicXML。系统会输出警告并继续处理。

**Q: `SyntaxError` 在执行 `codemelody execute` 时出现**

A: 确保输入文件包含有效的 Python 语法。可以使用 `python -m py_compile file.py` 验证。

### 日志调试

CodeMelody 使用 Python logging 模块输出调试信息。如需查看详细日志：

```bash
# 设置日志级别
export PYTHONLOGGING_LEVEL=DEBUG

# 或在代码中启用详细模式
codemelody parse <file> --verbose
```

### 隔离问题

1. **代码执行失败**：使用 `codemelody execute` 单独测试代码部分
2. **音乐生成失败**：使用 `codemelody parse` 生成 MusicXML 后用 music21 独立验证

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
