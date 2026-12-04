"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

interface ProgressProps extends React.HTMLAttributes<HTMLDivElement> {
  value: number;
}

const Progress = React.forwardRef<HTMLDivElement, ProgressProps>(
  ({ className, value, ...props }, ref) => (
    <div
      ref={ref}
      className={cn(
        "relative w-full overflow-hidden rounded-full bg-muted",
        className
      )}
      {...props}
    >
      <div
        className="h-full w-full translate-x-[0%] bg-primary transition-transform duration-500 ease-out"
        style={{ transform: `translateX(${(value || 0) * -1}%)` }}
      />
    </div>
  )
);
Progress.displayName = "Progress";

export { Progress };
