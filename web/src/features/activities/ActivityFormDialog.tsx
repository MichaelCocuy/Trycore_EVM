import { zodResolver } from "@hookform/resolvers/zod";
import { useForm, useWatch } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { StatusBadge } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useCreateActivity } from "@/hooks/useActivities";
import { calculateEvm } from "@/lib/evm";
import { formatIndex, formatMoney } from "@/lib/format";

const numericString = z
  .string()
  .refine((v) => /^\d+(\.\d+)?$/.test(v), { message: "Número inválido" });

const schema = z.object({
  name: z.string().min(1).max(160),
  bac: numericString,
  planned_percent: numericString.refine((v) => Number(v) >= 0 && Number(v) <= 1, {
    message: "Debe estar entre 0 y 1",
  }),
  actual_percent: numericString.refine((v) => Number(v) >= 0 && Number(v) <= 1, {
    message: "Debe estar entre 0 y 1",
  }),
  actual_cost: numericString,
});
type FormValues = z.infer<typeof schema>;

interface Props {
  projectId: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

const defaultValues: FormValues = {
  name: "",
  bac: "",
  planned_percent: "",
  actual_percent: "",
  actual_cost: "",
};

function safeNumber(v: string): number {
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
}

export function ActivityFormDialog({ projectId, open, onOpenChange }: Props) {
  const create = useCreateActivity(projectId);
  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
    control,
  } = useForm<FormValues>({ resolver: zodResolver(schema), defaultValues });

  const watched = useWatch({ control });

  const preview = calculateEvm({
    bac: safeNumber(watched.bac ?? ""),
    plannedPercent: safeNumber(watched.planned_percent ?? ""),
    actualPercent: safeNumber(watched.actual_percent ?? ""),
    actualCost: safeNumber(watched.actual_cost ?? ""),
  });

  const onSubmit = async (values: FormValues) => {
    try {
      await create.mutateAsync(values);
      toast.success("Actividad creada");
      reset(defaultValues);
      onOpenChange(false);
    } catch {
      toast.error("No se pudo crear la actividad");
    }
  };

  const messageFor = (status: typeof preview.costStatus): string => {
    const map: Record<typeof preview.costStatus, string> = {
      UNDER_BUDGET: "Bajo presupuesto",
      ON_BUDGET: "En presupuesto",
      OVER_BUDGET: "Sobre presupuesto",
      NOT_STARTED: "Sin costo registrado",
    };
    return map[status];
  };

  const scheduleMessageFor = (status: typeof preview.scheduleStatus): string => {
    const map: Record<typeof preview.scheduleStatus, string> = {
      AHEAD_OF_SCHEDULE: "Adelantado",
      ON_SCHEDULE: "En cronograma",
      BEHIND_SCHEDULE: "Atrasado",
      NOT_PLANNED: "Sin avance planificado",
    };
    return map[status];
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-3xl">
        <DialogHeader>
          <DialogTitle>Nueva actividad</DialogTitle>
        </DialogHeader>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <form onSubmit={handleSubmit(onSubmit)} className="grid grid-cols-2 gap-3">
            <div className="col-span-2">
              <Label htmlFor="name">Nombre</Label>
              <Input id="name" {...register("name")} />
              {errors.name && (
                <p className="text-xs text-red-600 mt-1">{errors.name.message}</p>
              )}
            </div>
            <div>
              <Label htmlFor="bac">BAC</Label>
              <Input id="bac" {...register("bac")} placeholder="1000" />
              {errors.bac && (
                <p className="text-xs text-red-600 mt-1">{errors.bac.message}</p>
              )}
            </div>
            <div>
              <Label htmlFor="actual_cost">AC</Label>
              <Input id="actual_cost" {...register("actual_cost")} placeholder="500" />
              {errors.actual_cost && (
                <p className="text-xs text-red-600 mt-1">{errors.actual_cost.message}</p>
              )}
            </div>
            <div>
              <Label htmlFor="planned_percent">% planificado (0–1)</Label>
              <Input id="planned_percent" {...register("planned_percent")} placeholder="0.5" />
              {errors.planned_percent && (
                <p className="text-xs text-red-600 mt-1">{errors.planned_percent.message}</p>
              )}
            </div>
            <div>
              <Label htmlFor="actual_percent">% real (0–1)</Label>
              <Input id="actual_percent" {...register("actual_percent")} placeholder="0.4" />
              {errors.actual_percent && (
                <p className="text-xs text-red-600 mt-1">{errors.actual_percent.message}</p>
              )}
            </div>
            <DialogFooter className="col-span-2 mt-2">
              <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
                Cancelar
              </Button>
              <Button type="submit" disabled={create.isPending}>
                Crear
              </Button>
            </DialogFooter>
          </form>

          {/* ★ Mejora: live EVM preview pane */}
          <aside className="rounded-lg border border-slate-200 dark:border-slate-800 p-4 bg-slate-50 dark:bg-slate-900/40">
            <p className="text-xs uppercase tracking-wide text-slate-500 mb-2">
              Preview EVM (cálculo local)
            </p>
            <dl className="space-y-1.5 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">PV</dt>
                <dd>{formatMoney(preview.pv)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">EV</dt>
                <dd>{formatMoney(preview.ev)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">CV</dt>
                <dd>{formatMoney(preview.cv)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">SV</dt>
                <dd>{formatMoney(preview.sv)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">CPI</dt>
                <dd>{preview.cpi === null ? "—" : formatIndex(String(preview.cpi))}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">SPI</dt>
                <dd>{preview.spi === null ? "—" : formatIndex(String(preview.spi))}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">EAC</dt>
                <dd>{preview.eac === null ? "—" : formatMoney(preview.eac)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">VAC</dt>
                <dd>{preview.vac === null ? "—" : formatMoney(preview.vac)}</dd>
              </div>
            </dl>
            <div className="flex gap-2 mt-3 flex-wrap">
              <StatusBadge status={preview.costStatus} message={messageFor(preview.costStatus)} />
              <StatusBadge
                status={preview.scheduleStatus}
                message={scheduleMessageFor(preview.scheduleStatus)}
              />
            </div>
            <p className="text-[10px] text-slate-400 mt-3">
              El cálculo local replica la lógica del dominio en Python para validación cruzada.
              El servidor recalcula al guardar.
            </p>
          </aside>
        </div>
      </DialogContent>
    </Dialog>
  );
}
