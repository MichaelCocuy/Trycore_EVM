import { Inbox } from "lucide-react";

interface Props {
  title: string;
  description: string;
}

export function EmptyState({ title, description }: Props) {
  return (
    <div className="text-center py-12 text-slate-500 dark:text-slate-400">
      <Inbox className="mx-auto" size={32} />
      <h2 className="mt-3 font-semibold">{title}</h2>
      <p className="text-sm mt-1">{description}</p>
    </div>
  );
}
