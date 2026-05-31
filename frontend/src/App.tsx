import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, Clock3, FileVideo, ListRestart, UploadCloud, XCircle } from "lucide-react";
import { createTask, getSummary, getTask, getTranscript, listTasks } from "./api";
import type { Task, Transcript } from "./types";

const statusText: Record<Task["status"], string> = {
  queued: "等待处理",
  extracting_audio: "提取音频",
  transcribing: "本地转写",
  summarizing: "生成总结",
  completed: "已完成",
  failed: "失败"
};

export function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [activeTask, setActiveTask] = useState<Task | null>(null);
  const [transcript, setTranscript] = useState<Transcript | null>(null);
  const [summary, setSummary] = useState<string>("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [notice, setNotice] = useState<string>("");

  useEffect(() => {
    refreshTasks();
  }, []);

  useEffect(() => {
    if (!activeTaskId) return;

    let disposed = false;
    const load = async () => {
      try {
        const task = await getTask(activeTaskId);
        if (disposed) return;
        setActiveTask(task);
        if (task.status === "completed") {
          const [nextTranscript, nextSummary] = await Promise.all([
            getTranscript(activeTaskId),
            getSummary(activeTaskId)
          ]);
          if (!disposed) {
            setTranscript(nextTranscript);
            setSummary(nextSummary);
            refreshTasks();
          }
        }
      } catch (error) {
        if (!disposed) setNotice(error instanceof Error ? error.message : "读取任务失败");
      }
    };

    load();
    const timer = window.setInterval(load, 2500);
    return () => {
      disposed = true;
      window.clearInterval(timer);
    };
  }, [activeTaskId]);

  const activeStatus = useMemo(() => (activeTask ? statusText[activeTask.status] : "未选择任务"), [activeTask]);

  async function refreshTasks() {
    try {
      setTasks(await listTasks());
    } catch {
      setTasks([]);
    }
  }

  async function submitVideo(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedFile) {
      setNotice("请选择一个视频文件");
      return;
    }

    setIsUploading(true);
    setNotice("");
    setTranscript(null);
    setSummary("");
    try {
      const task = await createTask(selectedFile);
      setActiveTaskId(task.id);
      setActiveTask(task);
      await refreshTasks();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "上传失败");
    } finally {
      setIsUploading(false);
    }
  }

  function openTask(task: Task) {
    setActiveTaskId(task.id);
    setActiveTask(task);
    setTranscript(null);
    setSummary("");
    setNotice("");
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="topbar">
          <div>
            <h1>视频总结工具</h1>
            <p>选择本机视频，自动提取音频、本地转文字，并用 DeepSeek 生成结构化中文总结。</p>
          </div>
          <button className="ghost-button" type="button" onClick={refreshTasks}>
            <ListRestart aria-hidden="true" />
            刷新历史
          </button>
        </header>

        <div className="grid">
          <section className="panel uploader">
            <h2>新建任务</h2>
            <form onSubmit={submitVideo}>
              <label className="dropzone">
                <UploadCloud aria-hidden="true" />
                <span>{selectedFile ? selectedFile.name : "选择视频文件"}</span>
                <input
                  accept="video/*"
                  type="file"
                  onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
                />
              </label>
              <button className="primary-button" type="submit" disabled={isUploading}>
                <FileVideo aria-hidden="true" />
                {isUploading ? "上传中..." : "开始处理"}
              </button>
            </form>
            {notice ? <p className="notice">{notice}</p> : null}
          </section>

          <section className="panel status-panel">
            <div className="status-heading">
              <h2>当前任务</h2>
              <StatusIcon status={activeTask?.status} />
            </div>
            <p className="task-name">{activeTask?.original_filename ?? "还没有选择任务"}</p>
            <div className="progress-track">
              <div className="progress-bar" style={{ width: `${activeTask?.progress ?? 0}%` }} />
            </div>
            <div className="status-row">
              <span>{activeStatus}</span>
              <strong>{activeTask?.progress ?? 0}%</strong>
            </div>
            {activeTask?.error ? <p className="error-text">{activeTask.error}</p> : null}
          </section>
        </div>

        <section className="results">
          <article className="panel result-panel">
            <h2>结构化总结</h2>
            {summary ? <pre className="markdown-output">{summary}</pre> : <EmptyState text="任务完成后会在这里显示 Markdown 总结。" />}
          </article>

          <article className="panel result-panel">
            <h2>转写文本</h2>
            {transcript?.segments?.length ? (
              <div className="transcript-list">
                {transcript.segments.map((segment, index) => (
                  <p key={`${segment.start}-${index}`}>
                    <time>{formatTime(segment.start)}</time>
                    <span>{segment.text}</span>
                  </p>
                ))}
              </div>
            ) : (
              <EmptyState text="转写会保留时间戳，方便回看视频。" />
            )}
          </article>
        </section>
      </section>

      <aside className="history">
        <h2>历史任务</h2>
        {tasks.length ? (
          <div className="task-list">
            {tasks.map((task) => (
              <button
                className={task.id === activeTaskId ? "task-item active" : "task-item"}
                key={task.id}
                type="button"
                onClick={() => openTask(task)}
              >
                <span>{task.original_filename}</span>
                <small>{statusText[task.status]} · {task.progress}%</small>
              </button>
            ))}
          </div>
        ) : (
          <EmptyState text="暂无历史任务。" />
        )}
      </aside>
    </main>
  );
}

function StatusIcon({ status }: { status?: Task["status"] }) {
  if (status === "completed") return <CheckCircle2 className="success-icon" aria-hidden="true" />;
  if (status === "failed") return <XCircle className="danger-icon" aria-hidden="true" />;
  return <Clock3 className="pending-icon" aria-hidden="true" />;
}

function EmptyState({ text }: { text: string }) {
  return <div className="empty-state">{text}</div>;
}

function formatTime(seconds: number) {
  const totalSeconds = Math.floor(seconds);
  const minutes = Math.floor(totalSeconds / 60);
  const rest = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(rest).padStart(2, "0")}`;
}
