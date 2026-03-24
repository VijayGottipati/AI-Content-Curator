import { NavLink, Route, Routes } from "react-router-dom";
import { BookOpen, Compass, Home, ListMusic, User } from "lucide-react";
import HomePage from "./pages/Home";
import PlaylistPage from "./pages/Playlist";
import LearningPathPage from "./pages/LearningPath";
import ProfilePage from "./pages/Profile";

const nav = [
  { to: "/", label: "Discover", icon: Home },
  { to: "/playlist", label: "Playlist", icon: ListMusic },
  { to: "/learning-path", label: "Learning path", icon: BookOpen },
  { to: "/profile", label: "Profile", icon: User },
];

export default function App() {
  return (
    <div className="min-h-screen font-sans text-slate-200 selection:bg-violet-500/30">
      <div className="mx-auto flex min-h-screen max-w-[1650px] gap-0 lg:gap-6 lg:p-6">
        <aside className="hidden lg:flex w-72 shrink-0 flex-col rounded-[2.5rem] border border-white/10 glass-panel p-6 animate-fade-in">
          <div className="flex items-center gap-4">
            <div className="relative flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500 via-fuchsia-500 to-fuchsia-600 shadow-glow transition-transform hover:scale-110 active:scale-95">
              <div className="absolute inset-0 rounded-2xl bg-white/20 blur-[2px]" />
              <span className="relative font-display text-2xl font-black text-white">C</span>
            </div>
            <div>
              <p className="font-display text-lg font-bold tracking-tight text-white">Curator</p>
              <div className="flex items-center gap-1.5">
                <div className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                <p className="text-[10px] font-bold uppercase tracking-widest text-slate-500">AI Powered</p>
              </div>
            </div>
          </div>
          
          <div className="mt-8 space-y-1.5">
            <p className="px-4 text-[11px] font-bold uppercase tracking-[0.2em] text-slate-500">Navigation</p>
            <nav className="space-y-1">
              {nav.map(({ to, label, icon: Icon }) => (
                <NavLink 
                  key={to} 
                  to={to} 
                  end={to === "/"} 
                  className={({ isActive }) => `nav-pill group w-full ${isActive ? "nav-pill-active" : ""}`}
                >
                  <Icon className="h-4.5 w-4.5 opacity-70 transition-transform group-hover:scale-110" strokeWidth={2.5} />
                  <span className="tracking-wide">{label}</span>
                </NavLink>
              ))}
            </nav>
          </div>

          <div className="mt-auto relative overflow-hidden rounded-[2rem] border border-white/10 bg-surface-900/80 p-5 shadow-inner group">
            <div className="absolute -right-4 -top-4 h-16 w-16 rounded-full bg-violet-500/10 blur-2xl group-hover:bg-violet-500/20 transition-all duration-500" />
            <p className="text-[10px] font-bold uppercase tracking-widest text-violet-400">Pro Tip</p>
            <p className="mt-3 text-sm leading-relaxed text-slate-300">
              Try: <span className="font-medium text-white italic">"Build a 30-day learning path on AI agents"</span>
            </p>
          </div>
        </aside>

        <div className="flex min-h-screen flex-1 flex-col lg:min-h-0 lg:rounded-[2.5rem] lg:border lg:border-white/10 lg:glass-panel lg:overflow-hidden animate-fade-in-up">
          <header className="sticky top-0 z-40 border-b border-white/5 bg-surface-950/80 px-4 py-4 backdrop-blur-2xl lg:hidden">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-fuchsia-600 shadow-glow-sm">
                  <Compass className="h-5 w-5 text-white" />
                </div>
                <div>
                  <p className="font-display text-base font-bold text-white leading-tight">Curator</p>
                  <p className="text-[11px] font-medium text-slate-500">AI content & learning</p>
                </div>
              </div>
            </div>
            <nav className="mt-4 grid grid-cols-4 gap-1.5">
              {nav.map(({ to, label, icon: Icon }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={to === "/"}
                  className={({ isActive }) =>
                    `nav-pill justify-center px-2 py-2 ${isActive ? "nav-pill-active" : ""}`
                  }
                >
                  <Icon className="h-4.5 w-4.5" strokeWidth={2.5} />
                  <span className="hidden sm:inline text-xs">{label}</span>
                </NavLink>
              ))}
            </nav>
          </header>
          <main className="flex-1 overflow-y-auto">
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/playlist" element={<PlaylistPage />} />
              <Route path="/learning-path" element={<LearningPathPage />} />
              <Route path="/profile" element={<ProfilePage />} />
            </Routes>
          </main>
        </div>
      </div>
    </div>
  );
}
