import { useState } from "react";
import { useParams } from "react-router-dom";

import { EmptyState } from "@/components/EmptyState";
import { EvmBarChart } from "@/components/EvmBarChart";
import { EvmHealthMatrix } from "@/components/EvmHealthMatrix";
import { KpiCard } from "@/components/KpiCard";
import { StatusBadge } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import { ActivityFormDialog } from "@/features/activities/ActivityFormDialog";
import { ActivityTable } from "@/features/activities/ActivityTable";
import { useActivities, useProject } from "@/hooks/useActivities";
import { formatIndex, formatMoney } from "@/lib/format";

export function ProjectDetailPage() {
  const { projectId = "" } = useParams();
  const projectQuery = useProject(projectId);
  const activitiesQuery = useActivities(projectId);
  const [addOpen, setAddOpen] = useState(false);

  if (projectQuery.isLoading || activitiesQuery.isLoading) {
    return <p className="text-slate-500">Cargando…</p>;
  }
  if (!projectQuery.data) return <p>Proyecto no encontrado.</p>;

  const { name, evm, activity_count } = projectQuery.data;
  const activities = activitiesQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{name}</h1>
        <Button onClick={() => setAddOpen(true)}>Nueva actividad</Button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <KpiCard label="PV" value={formatMoney(evm.pv)} />
        <KpiCard label="EV" value={formatMoney(evm.ev)} />
        <KpiCard label="EAC" value={formatMoney(evm.eac)} />
        <KpiCard label="CPI / SPI" value={`${formatIndex(evm.cpi)} / ${formatIndex(evm.spi)}`} />
      </div>

      <div className="flex gap-3 flex-wrap">
        <StatusBadge status={evm.cost_status} message={evm.cost_message} />
        <StatusBadge status={evm.schedule_status} message={evm.schedule_message} />
      </div>

      {activity_count === 0 ? (
        <EmptyState
          title="Sin actividades"
          description="Agrega la primera actividad para ver los indicadores."
        />
      ) : (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <EvmBarChart activities={activities} />
            <EvmHealthMatrix activities={activities} />
          </div>
          <ActivityTable activities={activities} projectId={projectId} />
        </>
      )}
      <ActivityFormDialog
        projectId={projectId}
        open={addOpen}
        onOpenChange={setAddOpen}
      />
    </div>
  );
}
