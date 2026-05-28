import type { CostStatus, ScheduleStatus } from "@/types/evm";
import { statusTone, toneClasses } from "@/lib/evm-colors";

interface Props {
  status: CostStatus | ScheduleStatus;
  message: string;
}

export function StatusBadge({ status, message }: Props) {
  const tone = statusTone(status);
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${toneClasses[tone]}`}
    >
      {message}
    </span>
  );
}
