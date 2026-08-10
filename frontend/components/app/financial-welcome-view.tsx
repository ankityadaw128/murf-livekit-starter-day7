'use client';

import React, { useState } from 'react';
import { Landmark, PhoneCall, ShieldCheck, CheckCircle2, Mic, AlertCircle, RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { AgentStatusBanner } from './agent-status-banner';
import { MicErrorModal } from './mic-error-modal';

interface FinancialWelcomeViewProps {
  startButtonText?: string;
  onStartCall: () => void;
  isCallEnded?: boolean;
  onRestartCall?: () => void;
}

export function FinancialWelcomeView({
  startButtonText = 'Connect to Financial Advisor',
  onStartCall,
  isCallEnded = false,
  onRestartCall,
  ref,
  ...props
}: React.ComponentProps<'div'> & FinancialWelcomeViewProps) {
  const [micError, setMicError] = useState(false);

  const handleStart = async () => {
    try {
      if (typeof navigator !== 'undefined' && navigator.mediaDevices?.getUserMedia) {
        // Pre-check microphone access
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        // Stop tracks immediately after checking
        stream.getTracks().forEach((track) => track.stop());
      }
      setMicError(false);
      if (isCallEnded && onRestartCall) {
        onRestartCall();
      } else {
        onStartCall();
      }
    } catch (err: any) {
      console.warn('Microphone permission pre-check failed:', err);
      setMicError(true);
    }
  };

  return (
    <div
      ref={ref}
      className="flex flex-col items-center justify-center min-h-[80vh] px-4 text-center max-w-3xl mx-auto space-y-8"
      {...props}
    >
      {/* Brand Header */}
      <div className="space-y-3">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-xs font-semibold tracking-wide">
          <Landmark className="size-4" />
          <span>JanSeva Financial AI</span>
        </div>

        <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight text-foreground">
          Financial Services Voice Assistant
        </h1>

        <p className="text-muted-foreground text-sm md:text-base max-w-xl mx-auto leading-relaxed">
          Instant guidance for government schemes, eligibility verification, and personalized caller memory.
        </p>
      </div>

      {/* State Banner */}
      <AgentStatusBanner state={isCallEnded ? 'ended' : 'ready'} />

      {/* Featured Schemes Badges */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5 w-full max-w-2xl">
        <div className="bg-card border border-border/60 rounded-xl p-3 text-left space-y-1 hover:border-emerald-500/40 transition-colors">
          <span className="text-xs font-bold text-foreground block">🌾 PM-Kisan</span>
          <span className="text-[11px] text-muted-foreground block">Income Support</span>
        </div>
        <div className="bg-card border border-border/60 rounded-xl p-3 text-left space-y-1 hover:border-emerald-500/40 transition-colors">
          <span className="text-xs font-bold text-foreground block">🚜 Fasal Bima</span>
          <span className="text-[11px] text-muted-foreground block">Crop Insurance</span>
        </div>
        <div className="bg-card border border-border/60 rounded-xl p-3 text-left space-y-1 hover:border-emerald-500/40 transition-colors">
          <span className="text-xs font-bold text-foreground block">💼 Mudra Loan</span>
          <span className="text-[11px] text-muted-foreground block">Small Business Credit</span>
        </div>
        <div className="bg-card border border-border/60 rounded-xl p-3 text-left space-y-1 hover:border-emerald-500/40 transition-colors">
          <span className="text-xs font-bold text-foreground block">🏦 Atal Pension</span>
          <span className="text-[11px] text-muted-foreground block">Retirement Support</span>
        </div>
      </div>

      {/* Action Button (State 1: Ready / State 5: Call Ended) */}
      <div className="space-y-3 w-full max-w-xs">
        <Button
          size="lg"
          onClick={handleStart}
          className="w-full h-13 rounded-2xl bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-sm tracking-wide shadow-lg shadow-emerald-600/20 gap-2.5 transition-all duration-200 hover:scale-[1.02]"
        >
          {isCallEnded ? (
            <>
              <RefreshCw className="size-4" />
              <span>Start New Call</span>
            </>
          ) : (
            <>
              <PhoneCall className="size-4" />
              <span>{startButtonText}</span>
            </>
          )}
        </Button>

        {isCallEnded && (
          <p className="text-xs text-muted-foreground flex items-center justify-center gap-1">
            <CheckCircle2 className="size-3.5 text-emerald-500" />
            Previous call completed & details saved
          </p>
        )}
      </div>

      {/* Privacy Guarantee Footer */}
      <div className="flex items-center justify-center gap-2 text-xs text-muted-foreground bg-muted/40 border border-border/40 px-4 py-2 rounded-full">
        <ShieldCheck className="size-4 text-emerald-600 shrink-0" />
        <span>Your privacy is protected: Bank account numbers and official IDs are never stored.</span>
      </div>

      {/* Mic Permission Error Modal */}
      <MicErrorModal
        isOpen={micError}
        onRetry={handleStart}
        onClose={() => setMicError(false)}
      />
    </div>
  );
}
