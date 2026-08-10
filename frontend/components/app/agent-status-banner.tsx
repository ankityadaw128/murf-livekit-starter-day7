'use client';

import React from 'react';
import { Loader2, Mic, Volume2, Sparkles, Radio, PhoneOff } from 'lucide-react';
import { cn } from '@/lib/shadcn/utils';

export type AgentDisplayState = 'ready' | 'connecting' | 'listening' | 'speaking' | 'thinking' | 'ended';

interface AgentStatusBannerProps {
  state: AgentDisplayState;
  className?: string;
}

export function AgentStatusBanner({ state, className }: AgentStatusBannerProps) {
  const getStatusConfig = () => {
    switch (state) {
      case 'connecting':
        return {
          label: 'Connecting to Financial Advisor...',
          subtext: 'Establishing secure voice stream',
          badgeClass: 'bg-amber-500/15 text-amber-600 border-amber-500/30 dark:text-amber-400',
          icon: <Loader2 className="size-4 animate-spin text-amber-500" />,
          animation: 'pulse',
        };

      case 'listening':
        return {
          label: 'Listening to you...',
          subtext: 'Speak into your microphone',
          badgeClass: 'bg-emerald-500/15 text-emerald-600 border-emerald-500/30 dark:text-emerald-400',
          icon: <Mic className="size-4 text-emerald-500 animate-pulse" />,
          animation: 'wave-user',
        };

      case 'speaking':
        return {
          label: 'Agent is speaking (Anisha)',
          subtext: 'Answering scheme eligibility details',
          badgeClass: 'bg-blue-500/15 text-blue-600 border-blue-500/30 dark:text-blue-400',
          icon: <Volume2 className="size-4 text-blue-500 animate-bounce" />,
          animation: 'wave-agent',
        };

      case 'thinking':
        return {
          label: 'Agent is thinking...',
          subtext: 'Checking eligibility database & facts',
          badgeClass: 'bg-purple-500/15 text-purple-600 border-purple-500/30 dark:text-purple-400',
          icon: <Sparkles className="size-4 text-purple-500 animate-spin" />,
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
          badgeClass: 'bg-emerald-500/15 text-emerald-600 border-emerald-500/30 dark:text-emerald-400',
          icon: <Radio className="size-4 text-emerald-500" />,
          animation: 'none',
        };
    }
  };

  const config = getStatusConfig();

  return (
    <div className={cn('flex flex-col items-center justify-center space-y-2 py-3 px-4', className)}>
      <div className={cn('flex items-center gap-2.5 px-4 py-2 rounded-full border shadow-xs transition-all duration-300', config.badgeClass)}>
        {config.icon}
        <span className="text-sm font-semibold tracking-wide">{config.label}</span>

        {/* Dynamic Wave Visualizer Bars */}
        {config.animation === 'wave-user' && (
          <div className="flex items-center gap-1 ml-1.5 h-4">
            <span className="w-1 bg-emerald-500 h-3 rounded-full animate-bounce [animation-delay:0ms]" />
            <span className="w-1 bg-emerald-500 h-4 rounded-full animate-bounce [animation-delay:150ms]" />
            <span className="w-1 bg-emerald-500 h-2 rounded-full animate-bounce [animation-delay:300ms]" />
          </div>
        )}

        {config.animation === 'wave-agent' && (
          <div className="flex items-center gap-1 ml-1.5 h-4">
            <span className="w-1 bg-blue-500 h-4 rounded-full animate-bounce [animation-delay:100ms]" />
            <span className="w-1 bg-blue-500 h-2 rounded-full animate-bounce [animation-delay:250ms]" />
            <span className="w-1 bg-blue-500 h-3.5 rounded-full animate-bounce [animation-delay:400ms]" />
          </div>
        )}
      </div>

      <p className="text-muted-foreground text-xs font-medium text-center">{config.subtext}</p>
    </div>
  );
}
