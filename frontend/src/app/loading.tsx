import React from "react";
import { Card, Skeleton } from "@/components/ui/primitives";

export default function Loading() {
  return (
    <Card className="flex flex-col gap-4">
      <Skeleton className="h-8 w-52" />
      <Skeleton className="h-64 w-full" />
    </Card>
  );
}
