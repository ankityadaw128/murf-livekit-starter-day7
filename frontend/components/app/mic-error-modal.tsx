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
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-xs p-4 animate-in fade-in duration-200">
      <div className="bg-card text-card-foreground border-destructive/30 max-w-md w-full rounded-2xl border p-6 shadow-2xl space-y-5">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-destructive/10 text-destructive rounded-full p-3">
              <MicOff className="size-6" />
            </div>
            <div>
              <h3 className="text-lg font-bold tracking-tight">Microphone Access Blocked</h3>
              <p className="text-muted-foreground text-xs">Permission required to talk to assistant</p>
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

        <div className="bg-muted/50 rounded-xl p-4 text-xs space-y-2 border border-border/50">
          <p className="font-semibold text-foreground flex items-center gap-1.5">
            <AlertTriangle className="size-4 text-amber-500 shrink-0" />
            How to enable your microphone:
          </p>
          <ol className="list-decimal list-inside space-y-1.5 text-muted-foreground leading-relaxed pl-1">
            <li>Look at the address bar at the top of your browser.</li>
            <li>
              Click the <span className="font-mono bg-muted px-1.5 py-0.5 rounded text-foreground font-semibold">🔒 Lock</span> or <span className="font-mono bg-muted px-1.5 py-0.5 rounded text-foreground font-semibold">⚙️ Settings</span> icon.
            </li>
            <li>Find <span className="font-semibold text-foreground">Microphone</span> and switch setting to <span className="font-semibold text-emerald-500">Allow</span>.</li>
            <li>Click the <span className="font-semibold text-foreground">Retry Access</span> button below.</li>
          </ol>
        </div>

        <div className="flex items-center justify-end gap-3 pt-2">
          <Button
            onClick={onRetry}
            className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-medium gap-2 rounded-xl"
          >
            <RefreshCw className="size-4 animate-spin-hover" />
            Retry Microphone Access
          </Button>
        </div>
      </div>
    </div>
  );
}
