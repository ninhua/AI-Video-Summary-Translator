# 本地网页视频总结工具

一个本机运行的网页应用：选择视频文件，后端提取音频并用本地 Whisper 转写，再调用 DeepSeek API 生成结构化中文总结。

## 目录

- `backend/`：FastAPI 后端、任务存储、FFmpeg 音频提取、Whisper 转写、DeepSeek 总结。
- `frontend/`：React + Vite 前端，提供上传、进度、历史任务、转写和总结查看。
- `tests/`：后端核心逻辑测试。

## 准备

1. 安装 Python 3.11+、Node.js 20+。
2. 复制环境变量：

```powershell
Copy-Item .env.example .env
```

3. 编辑 `.env`，填入：

```text
DEEPSEEK_API_KEY=你的 DeepSeek API Key
```

## 启动后端

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

首次转写会下载 Whisper 模型。默认模型是 `small`，CPU 模式 `int8`，可以在 `.env` 中调整。

## 启动前端

另开一个终端：

```powershell
cd frontend
npm install
npm run dev
```

打开 Vite 输出的本地地址，通常是：

```text
http://127.0.0.1:5173
```

## 数据保存

每个任务会保存在 `data/tasks/<task_id>/`：

- `source.<ext>`：上传的视频副本
- `audio.wav`：提取出的音频
- `metadata.json`：任务状态和进度
- `transcript.json`：带时间戳的转写结果
- `summary.md`：结构化中文总结

## 测试

在项目根目录运行：

```powershell
uv run python -m unittest tests.test_backend_core
```

## 当前边界

- 第一版面向本机个人使用，不做公网部署或多用户隔离。
- DeepSeek API Key 只由后端从 `.env` 读取，不进入前端代码。
- 长视频会分段总结后再合并，但没有做断点续跑和任务队列持久化。
