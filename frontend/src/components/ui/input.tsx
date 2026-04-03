import { cn } from "@/lib/utils";
import { forwardRef } from "react";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "w-full h-9 px-3 text-sm bg-white border border-border rounded-md text-ink placeholder:text-faint",
        "focus:outline-none focus:ring-1 focus:ring-accent/50 focus:border-accent/60",
        "disabled:opacity-40 disabled:cursor-not-allowed",
        "transition-colors",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";
