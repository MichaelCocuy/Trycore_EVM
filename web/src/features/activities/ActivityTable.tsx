import { Trash2 } from "lucide-react";
import { toast } from "sonner";

import { StatusBadge } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import { useDeleteActivity } from "@/hooks/useActivities";
import { formatIndex, formatMoney, formatPercent } from "@/lib/format";
import type { Activity } from "@/types/evm";

interface Props {
  activities: Activity[];
  projectId: string;
}

export function ActivityTable({ activities, projectId }: Props) {
  const del = useDeleteActivity(projectId);

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 dark:border-slate-800">
      <table className="w-full text-sm">
        <thead className="bg-slate-50 dark:bg-slate-900">
          <tr className="text-left">
            <th className="p-3">Nombre</th>
            <th className="p-3">BAC</th>
            <th className="p-3">% plan</th>
            <th className="p-3">% real</th>
            <th className="p-3">AC</th>
            <th className="p-3">CPI</th>
            <th className="p-3">SPI</th>
            <th className="p-3">Estado</th>
            <th className="p-3" />
          </tr>
        </thead>
        <tbody>
          {activities.map((a) => (
            <tr key={a.id} className="border-t border-slate-100 dark:border-slate-800">
              <td className="p-3">{a.name}</td>
              <td className="p-3">{formatMoney(a.bac)}</td>
              <td className="p-3">{formatPercent(a.planned_percent)}</td>
              <td className="p-3">{formatPercent(a.actual_percent)}</td>
              <td className="p-3">{formatMoney(a.actual_cost)}</td>
              <td className="p-3">{formatIndex(a.evm.cpi)}</td>
              <td className="p-3">{formatIndex(a.evm.spi)}</td>
              <td className="p-3">
                <StatusBadge status={a.evm.cost_status} message={a.evm.cost_message} />
              </td>
              <td className="p-3 text-right">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={async () => {
                    await del.mutateAsync(a.id);
                    toast.success("Actividad eliminada");
                  }}
                >
                  <Trash2 size={14} />
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
