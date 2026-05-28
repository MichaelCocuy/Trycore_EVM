import { Plus } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { EmptyState } from "@/components/EmptyState";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useProjects } from "@/hooks/useProjects";
import { ProjectFormDialog } from "./ProjectFormDialog";

export function ProjectListPage() {
  const { data, isLoading, isError } = useProjects();
  const [open, setOpen] = useState(false);

  if (isLoading) return <p className="text-slate-500">Cargando…</p>;
  if (isError) return <p className="text-red-600">Error al cargar proyectos.</p>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Proyectos</h1>
        <Button onClick={() => setOpen(true)}>
          <Plus className="mr-2" size={16} /> Nuevo proyecto
        </Button>
      </div>
      {data && data.length === 0 ? (
        <EmptyState
          title="Sin proyectos aún"
          description="Crea tu primer proyecto para empezar a registrar actividades."
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data?.map((p) => (
            <Link key={p.id} to={`/projects/${p.id}`}>
              <Card className="hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle>{p.name}</CardTitle>
                </CardHeader>
                <CardContent className="text-sm text-slate-600 dark:text-slate-400">
                  {p.description ?? "Sin descripción"}
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}
      <ProjectFormDialog open={open} onOpenChange={setOpen} />
    </div>
  );
}
