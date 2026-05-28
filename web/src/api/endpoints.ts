import type { Activity, ProjectDetail, ProjectSummary } from "../types/evm";
import { api } from "./client";

export const projectsApi = {
  list: () => api<ProjectSummary[]>("/projects"),
  get: (id: string) => api<ProjectDetail>(`/projects/${id}`),
  create: (data: { name: string; description?: string | null }) =>
    api<ProjectSummary>("/projects", { method: "POST", body: JSON.stringify(data) }),
  update: (id: string, data: Partial<{ name: string; description: string | null }>) =>
    api<ProjectSummary>(`/projects/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  remove: (id: string) => api<void>(`/projects/${id}`, { method: "DELETE" }),
};

export const activitiesApi = {
  listByProject: (projectId: string) =>
    api<Activity[]>(`/projects/${projectId}/activities`),
  create: (
    projectId: string,
    data: {
      name: string;
      bac: string;
      planned_percent: string;
      actual_percent: string;
      actual_cost: string;
    },
  ) =>
    api<Activity>(`/projects/${projectId}/activities`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  update: (
    id: string,
    data: Partial<{
      name: string;
      bac: string;
      planned_percent: string;
      actual_percent: string;
      actual_cost: string;
    }>,
  ) => api<Activity>(`/activities/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  remove: (id: string) => api<void>(`/activities/${id}`, { method: "DELETE" }),
};
