import Image from "next/image";
import { cn } from "@/lib/utils";

interface FilmPosterProps {
  src?: string | null;
  alt: string;
  className?: string;
  priority?: boolean;
  sizes?: string;
}

export function FilmPoster({ src, alt, className, priority, sizes }: FilmPosterProps) {
  return (
    <div className={cn("relative aspect-poster bg-inset rounded-md overflow-hidden", className)}>
      {src ? (
        <Image
          src={src}
          alt={alt}
          fill
          sizes={sizes || "(max-width: 768px) 50vw, 200px"}
          className="object-cover"
          priority={priority}
        />
      ) : (
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-faint text-xs text-center px-2 leading-relaxed">{alt}</span>
        </div>
      )}
    </div>
  );
}
