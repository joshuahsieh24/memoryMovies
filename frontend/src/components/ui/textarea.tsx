import { cn } from "@/lib/utils";
import { forwardRef } from "react";

interface TextareaProps extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className, ...props }, ref) => (
    <textarea
      ref={ref}
      className={cn(
        "w-full px-3 py-2.5 text-sm bg-white border border-border rounded-md text-ink placeholder:text-faint",
        "focus:outline-none focus:ring-1 focus:ring-accent/50 focus:border-accent/60",
        "resize-none disabled:opacity-40 disabled:cursor-not-allowed",
        "transition-colors leading-relaxed",
        className
      )}
      {...props}
    />
  )
);
Textarea.displayName = "Textarea";
