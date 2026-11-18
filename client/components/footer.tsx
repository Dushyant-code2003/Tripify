import { Heart, Code2 } from "lucide-react";

export default function Footer() {
  return (
    <footer className="bg-card mt-20 border-t border-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-center sm:text-left text-muted-foreground text-sm">
            © 2026 Tripify — Living Visual Travel Chronicles. All rights reserved.
          </p>
          <div className="flex items-center justify-center gap-2 text-sm text-muted-foreground">
            <span className="flex items-center gap-1">
              Crafted with <Heart className="w-4 h-4 text-red-500 fill-current" /> by
            </span>
            <span className="text-foreground font-semibold flex items-center gap-1.5">
              <Code2 className="w-4 h-4 text-primary" />
              Dushyant Patidar
            </span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-primary/10 text-primary font-medium">
              Developer
            </span>
          </div>
        </div>
      </div>
    </footer>
  );
}
