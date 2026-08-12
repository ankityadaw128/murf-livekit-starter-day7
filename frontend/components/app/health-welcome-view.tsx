'use client';

import React, { useState } from 'react';
import {
  CheckCircle2,
  Clock,
  HeartPulse,
  Hospital,
  Phone,
  PhoneCall,
  RefreshCw,
  Stethoscope,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AgentStatusBanner } from './agent-status-banner';
import { LiveTranscriptViewer } from './live-transcript-viewer';
import { MicErrorModal } from './mic-error-modal';

interface HealthWelcomeViewProps {
  startButtonText?: string;
  onStartCall: () => void;
  isCallEnded?: boolean;
  onRestartCall?: () => void;
  callDuration?: string;
}

export function HealthWelcomeView({
  startButtonText = 'TAP TO CONNECT',
  onStartCall,
  isCallEnded = false,
  onRestartCall,
  callDuration,
  ref,
  ...props
}: React.ComponentProps<'div'> & HealthWelcomeViewProps) {
  const [micError, setMicError] = useState(false);

  const handleStart = async () => {
    try {
      if (typeof navigator !== 'undefined' && navigator.mediaDevices?.getUserMedia) {
        // Pre-check microphone access
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach((track) => track.stop());
      }
      setMicError(false);
      if (isCallEnded && onRestartCall) {
        onRestartCall();
      } else {
        onStartCall();
      }
    } catch (err: unknown) {
      console.warn('Microphone permission pre-check failed:', err);
      setMicError(true);
    }
  };

  return (
    <div
      ref={ref}
      className="text-foreground mx-auto flex min-h-screen max-w-7xl flex-col items-center space-y-6 px-4 py-6"
      {...props}
    >
      {/* Brand Header — Health Saathi on left, AgentStatusBanner centered in middle line */}
      <div className="border-border/40 flex w-full flex-col items-center justify-between gap-4 border-b pb-4 md:flex-row">
        <div className="flex items-center gap-3">
          <div className="flex size-10 items-center justify-center rounded-xl border border-teal-500/30 bg-teal-500/10 text-teal-600 dark:text-teal-400">
            <HeartPulse className="size-6 animate-pulse text-teal-500" />
          </div>
          <div className="text-left">
            <h1 className="text-foreground text-xl font-bold tracking-tight md:text-2xl">
              Health Saathi
            </h1>
            <p className="text-muted-foreground text-xs">Voice AI Health Assistant</p>
          </div>
        </div>

        {/* Center Banner in Health Saathi Header Line */}
        <div className="flex items-center justify-center">
          <AgentStatusBanner state={isCallEnded ? 'ended' : 'ready'} />
        </div>

        <div className="hidden text-right md:block">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-teal-500/30 bg-teal-500/10 px-3 py-1 text-xs font-semibold text-teal-600 dark:text-teal-400">
            <span className="size-2 animate-ping rounded-full bg-teal-500" />
            Live Voice Stream
          </span>
        </div>
      </div>

      {/* Main Split-Screen Grid Layout */}
      <div className="grid w-full grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
        {/* Left Column: Voice Call Control Panel (5 Cols) */}
        <div className="border-border/60 bg-card/80 flex flex-col items-center space-y-6 rounded-2xl border p-6 shadow-sm backdrop-blur-md lg:col-span-5">
          <div className="space-y-1 text-center">
            <h2 className="text-foreground text-lg font-bold">Voice Assistant</h2>
            <p className="text-muted-foreground text-xs">
              Instant triage, PHC lookup, and helpline navigation
            </p>
          </div>

          {/* Central Call Trigger & Speech Wave Visualizer */}
          <div className="flex w-full flex-col items-center justify-center py-6">
            <div className="relative flex size-32 items-center justify-center rounded-full border-2 border-teal-500/40 bg-teal-500/10 shadow-inner">
              <div className="absolute inset-0 animate-ping rounded-full bg-teal-500/10 opacity-75" />
              <PhoneCall className="size-12 text-teal-500" />
            </div>
          </div>

          {/* Connect Button */}
          <div className="w-full space-y-2">
            <Button
              size="lg"
              onClick={handleStart}
              className="h-14 w-full gap-2.5 rounded-xl bg-teal-600 text-base font-bold tracking-wide text-white shadow-lg shadow-teal-600/30 transition-all duration-200 hover:scale-[1.01] hover:bg-teal-700"
            >
              {isCallEnded ? (
                <>
                  <RefreshCw className="size-5" />
                  <span>Start New Call</span>
                </>
              ) : (
                <>
                  <PhoneCall className="size-5" />
                  <span>{startButtonText}</span>
                </>
              )}
            </Button>

            {isCallEnded && (
              <div className="flex flex-col items-center justify-center gap-1.5 pt-1 text-xs">
                <p className="flex items-center justify-center gap-1 font-medium text-teal-600 dark:text-teal-400">
                  <CheckCircle2 className="size-3.5 text-teal-500" />
                  Previous health call completed & saved
                </p>
                {callDuration && (
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-teal-500/30 bg-teal-500/10 px-3 py-1 text-xs font-bold text-teal-600 shadow-xs dark:text-teal-400">
                    <Clock className="size-3.5 text-teal-500" />
                    <span>Call Duration: {callDuration}</span>
                  </span>
                )}
              </div>
            )}
          </div>

          {/* Quick Health Capabilities Pills */}
          <div className="grid w-full grid-cols-1 gap-2 pt-2 sm:grid-cols-3">
            <div className="flex items-center gap-2 rounded-lg border border-teal-500/20 bg-teal-500/5 p-2 text-left">
              <Stethoscope className="size-4 shrink-0 text-teal-500" />
              <div>
                <span className="text-foreground block text-[11px] font-bold">Triage</span>
                <span className="text-muted-foreground block text-[9px]">RED/YELLOW/GREEN</span>
              </div>
            </div>

            <div className="flex items-center gap-2 rounded-lg border border-teal-500/20 bg-teal-500/5 p-2 text-left">
              <Hospital className="size-4 shrink-0 text-teal-500" />
              <div>
                <span className="text-foreground block text-[11px] font-bold">PHC Finder</span>
                <span className="text-muted-foreground block text-[9px]">Nearest OPD</span>
              </div>
            </div>

            <div className="flex items-center gap-2 rounded-lg border border-teal-500/20 bg-teal-500/5 p-2 text-left">
              <Phone className="size-4 shrink-0 text-teal-500" />
              <div>
                <span className="text-foreground block text-[11px] font-bold">108 Helpline</span>
                <span className="text-muted-foreground block text-[9px]">Ambulance</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Live Conversation Script & Transcript (7 Cols) */}
        <div className="w-full space-y-4 lg:col-span-7">
          <LiveTranscriptViewer isCallEnded={isCallEnded} />
        </div>
      </div>

      {/* Mic Permission Error Modal (Step 4) */}
      <MicErrorModal isOpen={micError} onRetry={handleStart} onClose={() => setMicError(false)} />
    </div>
  );
}
