'use client';

import React from 'react';
import { Loader2, Mic, PhoneOff, Radio, Sparkles, Volume2 } from 'lucide-react';
import { cn } from '@/lib/shadcn/utils';

export type AgentDisplayState =
  | 'ready'
  | 'connecting'
  | 'listening'
  | 'speaking'
  | 'thinking'
  | 'ended';

interface AgentStatusBannerProps {
  state: AgentDisplayState;
  className?: string;
}

export function AgentStatusBanner({ state, className }: AgentStatusBannerProps) {
  const getStatusConfig = () => {
    switch (state) {
      case 'connecting':
        return {
          label: 'Connecting to Saarthi Health AI...',
          subtext: 'Establishing secure voice stream',
          badgeClass: 'bg-amber-500/15 text-amber-600 border-amber-500/30 dark:text-amber-400',
          icon: <Loader2 className="size-4 animate-spin text-amber-500" />,
          animation: 'pulse',
        };

      case 'listening':
        return {
          label: 'Listening to you...',
          subtext: 'Speak into your microphone',
          badgeClass:
            'bg-emerald-500/15 text-emerald-600 border-emerald-500/30 dark:text-emerald-400',
          icon: <Mic className="size-4 animate-pulse text-emerald-500" />,
          animation: 'wave-user',
        };

      case 'speaking':
        return {
          label: 'Saarthi AI is speaking (Anisha)',
          subtext: 'Providing health access & triage guidance',
          badgeClass: 'bg-teal-500/15 text-teal-600 border-teal-500/30 dark:text-teal-400',
          icon: <Volume2 className="size-4 animate-bounce text-teal-500" />,
          animation: 'wave-agent',
        };

      case 'thinking':
        return {
          label: 'Saarthi AI is analyzing...',
          subtext: 'Evaluating triage protocols & registry database',
          badgeClass: 'bg-purple-500/15 text-purple-600 border-purple-500/30 dark:text-purple-400',
          icon: <Sparkles className="size-4 animate-spin text-purple-500" />,
          animation: 'pulse',
        };

      case 'ended':
        return {
          label: 'Call ended',
          subtext: 'Session summary saved',
          badgeClass: 'bg-slate-500/15 text-slate-600 border-slate-500/30 dark:text-slate-400',
          icon: <PhoneOff className="size-4 text-slate-500" />,
          animation: 'none',
        };

      case 'ready':
      default:
        return {
          label: 'Ready to Connect',
          subtext: 'Press button below to begin voice call',
          badgeClass:
            'bg-emerald-500/15 text-emerald-600 border-emerald-500/30 dark:text-emerald-400',
          icon: <Radio className="size-4 text-emerald-500" />,
          animation: 'none',
        };
    }
  };

  const config = getStatusConfig();

  return (
    <div className={cn('flex flex-col items-center justify-center space-y-2 px-4 py-3', className)}>
      <div
        className={cn(
          'flex items-center gap-2.5 rounded-full border px-4 py-2 shadow-xs transition-all duration-300',
          config.badgeClass
        )}
      >
        {config.icon}
        <span className="text-sm font-semibold tracking-wide">{config.label}</span>

        {/* Dynamic Wave Visualizer Bars */}
        {config.animation === 'wave-user' && (
          <div className="ml-1.5 flex h-4 items-center gap-1">
            <span className="h-3 w-1 animate-bounce rounded-full bg-emerald-500 [animation-delay:0ms]" />
            <span className="h-4 w-1 animate-bounce rounded-full bg-emerald-500 [animation-delay:150ms]" />
            <span className="h-2 w-1 animate-bounce rounded-full bg-emerald-500 [animation-delay:300ms]" />
          </div>
        )}

        {config.animation === 'wave-agent' && (
          <div className="ml-1.5 flex h-4 items-center gap-1">
            <span className="h-4 w-1 animate-bounce rounded-full bg-blue-500 [animation-delay:100ms]" />
            <span className="h-2 w-1 animate-bounce rounded-full bg-blue-500 [animation-delay:250ms]" />
            <span className="h-3.5 w-1 animate-bounce rounded-full bg-blue-500 [animation-delay:400ms]" />
          </div>
        )}
      </div>

      <p className="text-muted-foreground text-center text-xs font-medium">{config.subtext}</p>
    </div>
  );
}
