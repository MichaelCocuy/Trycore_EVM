import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { Activity } from "@/types/evm";

interface Props {
  activities: Activity[];
}

export function EvmBarChart({ activities }: Props) {
  const data = activities.map((a) => ({
    name: a.name,
    PV: Number(a.evm.pv),
    EV: Number(a.evm.ev),
    AC: Number(a.actual_cost),
  }));
  return (
    <div className="h-64">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="PV" fill="#94A3B8" />
          <Bar dataKey="EV" fill="#10B981" />
          <Bar dataKey="AC" fill="#EF4444" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
