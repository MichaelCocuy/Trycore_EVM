import { ThemeToggle } from "./components/ThemeToggle";

export default function App() {
  return (
    <div className="min-h-screen p-6">
      <header className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Trycore EVM</h1>
        <ThemeToggle />
      </header>
      <main className="mt-8 text-slate-600 dark:text-slate-400">
        Frontend skeleton — paths and tooling verified.
      </main>
    </div>
  );
}
