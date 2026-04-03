import { cn } from "@/lib/utils";

interface SkeletonProps extends React.HTMLAttributes<HTMLDivElement> {}

export function Skeleton({ className, ...props }: SkeletonProps) {
  return (
    <div
      className={cn("rounded-md shimmer", className)}
      {...props}
    />
  );
}

export function PosterSkeleton({ className }: { className?: string }) {
  return (
    <div className={cn("aspect-poster rounded-md shimmer", className)} />
  );
}
