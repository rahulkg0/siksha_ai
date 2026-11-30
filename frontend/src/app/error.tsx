"use client";

import React from "react";
import { Button, Card } from "@/components/ui/primitives";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error;
  reset: () => void;
}) {
  return (
    <Card className="flex flex-col items-center gap-4 py-10 text-center">
      <h2 className="text-xl font-extrabold text-indigo-950">
        Something paused in your classroom
      </h2>
      <p className="max-w-md text-sm font-semibold text-slate-600">
        {error.message || "Please try reloading this page."}
      </p>
      <Button variant="primary" onClick={reset}>
        Try Again
      </Button>
    </Card>
  );
}
