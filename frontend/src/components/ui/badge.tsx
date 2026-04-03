import { cn } from "@/lib/utils";

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "accent" | "muted";
}

export function Badge({ className, variant = "default", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2 py-0.5 rounded text-2xs font-medium",
        variant === "default" && "bg-inset text-muted",
        variant === "accent" && "bg-accent/10 text-accent",
        variant === "muted" && "text-faint border border-border",
        className
      )}
      {...props}
    />
  );
}
