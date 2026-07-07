"use client";

import { useEffect, useState } from "react";

type ApiHealth = { status: string } | null;

export default function HomePage() {
  const [health, setHealth] = useState<ApiHealth>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    fetch(`${apiUrl}/health`)
      .then((res) => res.json())
      .then(setHealth)
      .catch(() => setError("API injoignable — vérifiez que le service `api` tourne."));
  }, []);

  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-6 px-6">
      <div className="text-center">
        <h1 className="text-3xl font-semibold tracking-tight">Welyne One</h1>
        <p className="text-slate-500 mt-1">Agent IA RH — dashboard recruteur</p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white px-6 py-4 shadow-sm w-full max-w-md">
        <p className="text-sm font-medium text-slate-600 mb-2">Statut Phase 0</p>
        {health && (
          <p className="text-emerald-600 text-sm">
            ✓ API connectée — statut : <span className="font-mono">{health.status}</span>
          </p>
        )}
        {error && <p className="text-red-600 text-sm">{error}</p>}
        {!health && !error && <p className="text-slate-400 text-sm">Connexion à l'API…</p>}
      </div>

      <p className="text-xs text-slate-400 max-w-md text-center">
        Cette page sera remplacée par le vrai dashboard (liste des candidatures, pipeline,
        éditeur de pondérations) à partir de la Phase 1 — voir README racine du repo.
      </p>
    </main>
  );
}
