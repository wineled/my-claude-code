# my-claude-code

> 一个功能完整的 AI 编程助手命令行工具

## 特性

- ✅ 交互式对话
- ✅ 代码生成
- ✅ 代码分析
- ✅ 代码重构
- ✅ 文档生成
- ✅ 测试生成
- ✅ 支持 OpenAI / Anthropic / 本地模型

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 配置 API Key
```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env，填入你的 API Key
```

### 运行
```bash
python -m my_claude_code
```

## 使用示例

### 交互模式
```
You: 帮我创建一个 FastAPI 项目
AI: 好的，我来帮你创建...
```

### 单命令模式
```bash
python -m my_claude_code "分析这个项目"
```

## 功能

1. 代码生成
2. 代码分析
3. 代码重构
4. 文档生成
5. 测试生成
6. 项目初始化

## 许可证

MIT
