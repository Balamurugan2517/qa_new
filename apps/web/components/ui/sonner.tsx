"use client";

import { Toaster as SonnerToaster, toast } from "sonner";

export { toast };

export function Toaster() {
  return (
    <SonnerToaster
      className="toaster data-[toast]:bg-background data-[toast]:text-foreground"
      richColors
      visibleToasts={4}
      closeButton
    />
  );
}
