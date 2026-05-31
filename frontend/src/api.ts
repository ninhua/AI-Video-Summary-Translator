import type { Task, Transcript } from "./types";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `请求失败：${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function createTask(file: File): Promise<Task> {
  const formData = new FormData();
  formData.append("file", file);
  return request<Task>("/api/tasks", {
    method: "POST",
    body: formData
  });
}

export function listTasks(): Promise<Task[]> {
  return request<Task[]>("/api/tasks");
}

export function getTask(taskId: string): Promise<Task> {
  return request<Task>(`/api/tasks/${taskId}`);
}

export function getTranscript(taskId: string): Promise<Transcript> {
  return request<Transcript>(`/api/tasks/${taskId}/transcript`);
}

export async function getSummary(taskId: string): Promise<string> {
  const data = await request<{ summary: string }>(`/api/tasks/${taskId}/summary`);
  return data.summary;
}
