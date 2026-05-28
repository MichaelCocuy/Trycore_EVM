import {
  Label,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

import type { Activity } from "@/types/evm";

interface Props {
  activities: Activity[];
}

export function EvmHealthMatrix({ activities }: Props) {
  const data = activities
    .filter((a) => a.evm.cpi !== null && a.evm.spi !== null)
    .map((a) => ({
      name: a.name,
      cpi: Number(a.evm.cpi),
      spi: Number(a.evm.spi),
    }));

  if (data.length === 0) {
    return (
      <div className="rounded-lg border border-slate-200 dark:border-slate-800 p-6 text-center text-sm text-slate-500">
        Sin actividades con CPI/SPI calculables aún.
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-slate-200 dark:border-slate-800 p-4 bg-white dark:bg-slate-900">
      <p className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400 mb-2">
        Matriz de salud (CPI vs SPI)
      </p>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 16, right: 16, bottom: 36, left: 16 }}>
            <XAxis type="number" dataKey="cpi" domain={[0, 2]} name="CPI">
              <Label value="CPI (eficiencia de costo)" position="bottom" offset={20} />
            </XAxis>
            <YAxis type="number" dataKey="spi" domain={[0, 2]} name="SPI">
              <Label value="SPI (cronograma)" angle={-90} position="left" offset={-4} />
            </YAxis>
            <ZAxis range={[80, 80]} />
            <ReferenceLine x={1} stroke="#94A3B8" strokeDasharray="4 4" />
            <ReferenceLine y={1} stroke="#94A3B8" strokeDasharray="4 4" />
            <Tooltip
              cursor={{ strokeDasharray: "3 3" }}
              formatter={(value: number) => value.toFixed(2)}
            />
            <Scatter data={data} fill="#10B981" />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
      <div className="grid grid-cols-2 gap-2 mt-3 text-xs">
        <div className="text-emerald-700 dark:text-emerald-300">↗ Sano (CPI≥1, SPI≥1)</div>
        <div className="text-amber-700 dark:text-amber-300">↖ Sobrecosto, adelantado</div>
        <div className="text-amber-700 dark:text-amber-300">↘ Eficiente, atrasado</div>
        <div className="text-red-700 dark:text-red-300">↙ Crítico (CPI&lt;1, SPI&lt;1)</div>
      </div>
    </div>
  );
}
