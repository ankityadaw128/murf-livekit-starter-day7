'use client';

import React from 'react';
import { AlertTriangle, MicOff, RefreshCw, X } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface MicErrorModalProps {
  isOpen: boolean;
  onRetry: () => void;
  onClose?: () => void;
}

export function MicErrorModal({ isOpen, onRetry, onClose }: MicErrorModalProps) {
  if (!isOpen) return null;

  return (
    <div className="animate-in fade-in fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-xs duration-200">
      <div className="bg-card text-card-foreground border-destructive/30 w-full max-w-md space-y-5 rounded-2xl border p-6 shadow-2xl">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-destructive/10 text-destructive rounded-full p-3">
              <MicOff className="size-6" />
            </div>
            <div>
              <h3 className="text-lg font-bold tracking-tight">Microphone Access Blocked</h3>
              <p className="text-muted-foreground text-xs">
                Permission required to talk to assistant
              </p>
            </div>
          </div>
          {onClose && (
            <button
              onClick={onClose}
              className="text-muted-foreground hover:text-foreground rounded-lg p-1 transition-colors"
            >
              <X className="size-5" />
            </button>
          )}
        </div>

        <div className="bg-muted/50 border-border/50 space-y-2 rounded-xl border p-4 text-xs">
          <p className="text-foreground flex items-center gap-1.5 font-semibold">
            <AlertTriangle className="size-4 shrink-0 text-amber-500" />
            How to enable your microphone:
          </p>
          <ol className="text-muted-foreground list-inside list-decimal space-y-1.5 pl-1 leading-relaxed">
            <li>Look at the address bar at the top of your browser.</li>
            <li>
              Click the{' '}
              <span className="bg-muted text-foreground rounded px-1.5 py-0.5 font-mono font-semibold">
                🔒 Lock
              </span>{' '}
              or{' '}
              <span className="bg-muted text-foreground rounded px-1.5 py-0.5 font-mono font-semibold">
                ⚙️ Settings
              </span>{' '}
              icon.
            </li>
            <li>
              Find <span className="text-foreground font-semibold">Microphone</span> and switch
              setting to <span className="font-semibold text-emerald-500">Allow</span>.
            </li>
            <li>
              Click the <span className="text-foreground font-semibold">Retry Access</span> button
              below.
            </li>
          </ol>
        </div>

        <div className="flex items-center justify-end gap-3 pt-2">
          <Button
            onClick={onRetry}
            className="w-full gap-2 rounded-xl bg-emerald-600 font-medium text-white hover:bg-emerald-700"
          >
            <RefreshCw className="animate-spin-hover size-4" />
            Retry Microphone Access
          </Button>
        </div>
      </div>
    </div>
  );
}
