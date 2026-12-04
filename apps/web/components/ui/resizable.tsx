"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

const ResizablePanelGroup = ({
  className,
  children,
  ...props
}: React.ComponentProps<"div">) => (
  <div className={cn("flex h-full w-full flex-col", className)} {...props}>
    {children}
  </div>
);

const ResizablePanel = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(
  ({ className, ...props }, ref) => (
    <div ref={ref} className={cn("flex-1", className)} {...props} />
  )
);
ResizablePanel.displayName = "ResizablePanel";

const ResizableHandle = ({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) => (
  <div className={cn("relative flex w-px items-center justify-center bg-border", className)} {...props}>
    <div className="h-4 w-px rounded-lg bg-border" />
  </div>
);
ResizableHandle.displayName = "ResizableHandle";

export { ResizablePanelGroup, ResizablePanel, ResizableHandle };
