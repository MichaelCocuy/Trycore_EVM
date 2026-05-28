import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { activitiesApi, projectsApi } from "@/api/endpoints";

const projectKey = (projectId: string) => ["projects", projectId];
const activitiesKey = (projectId: string) => ["projects", projectId, "activities"];

export function useProject(projectId: string) {
  return useQuery({ queryKey: projectKey(projectId), queryFn: () => projectsApi.get(projectId) });
}

export function useActivities(projectId: string) {
  return useQuery({
    queryKey: activitiesKey(projectId),
    queryFn: () => activitiesApi.listByProject(projectId),
  });
}

export function useCreateActivity(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: Parameters<typeof activitiesApi.create>[1]) =>
      activitiesApi.create(projectId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: activitiesKey(projectId) });
      qc.invalidateQueries({ queryKey: projectKey(projectId) });
    },
  });
}

export function useDeleteActivity(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: activitiesApi.remove,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: activitiesKey(projectId) });
      qc.invalidateQueries({ queryKey: projectKey(projectId) });
    },
  });
}
